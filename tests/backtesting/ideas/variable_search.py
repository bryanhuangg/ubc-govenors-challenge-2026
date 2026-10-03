"""Idea: which tracker variables earn a slot in the forecasting BVAR?

A bounded greedy search, not a blind one. Every variant is the six-variable
baseline with one change (round 1) or two (round 2), estimated as a BVAR(4)
and walk-forward backtested on one common sample so every variant faces the
same folds. The rule for what advances and what wins is fixed in
``notebooks/2026-10-03_assumptions.md`` before the first run.

    from backtesting.ideas import variable_search as vs
    df = vs.common_panel()
    vs.run_all(vs.round1(), df, jobs=6)            # cached per variant under reports/variable_search/ by default
    table = vs.score_table(vs.round1())
    winners = vs.advance(table)
    vs.run_all(vs.round2(winners), df, jobs=6)

Each variant's fold errors are written to ``<out>/<id>.csv`` (``reports/variable_search/`` by default)
once and read back after that, so a notebook can be re-run without
re-estimating anything. Pass ``force=True`` to redo a variant.
"""

from __future__ import annotations

import os
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace
from pathlib import Path

import pandas as pd

import backtesting
from backtesting import ModelSpec, ModelType, errors_from_csv, errors_to_csv, quick_run, ratio_from_errors
from helpers import panel
from models import bvar

REPO = Path(backtesting.__file__).resolve().parents[2]
OUT = REPO / "reports" / "variable_search"

TARGET = "CPI_TRIM"
BASELINE: tuple[str, ...] = ("CPI_TRIM", "BCPI", "OUTPUT_GAP", "UNEMP", "POLICY_RATE", "USDCAD")
#: Own-lag prior mean of zero (rates, gaps, growth rates); everything else gets a random walk.
STATIONARY: frozenset[str] = frozenset({
    "CPI_TRIM", "CPI_TOTAL", "OUTPUT_GAP", "UNEMP", "GDP_GROWTH",
    "OUTPUT_GAP_INTEGRATED", "OUTPUT_GAP_EMF", "NHPI", "EI_BENEFICIARIES", "INFEXP_CONSENSUS", "INFEXP_BOND",
    # the everything round: rates, shares, balances and y/y growth rates revert; log levels and yields get the random walk
    "GSCPI", "WAGE_SEPH", "WAGE_LFS_MICRO", "WAGE_LFS", "ULC_BUSINESS", "ULC_TOTAL", "IPPI", "POPULATION",
    "LT_UNEMP_SHARE", "UNEMP_ON", "UNEMP_QC", "EMP_RATE_PRIME", "PARTICIPATION",
    "BOS_LABOUR_SHORTAGE", "BOS_LABOUR_SHORTAGE_INTENSITY",
})
#: Candidates from the 2026-10-03 screen (reports/eda/2026-10-03_variable_search/ranking.md), top two tiers, with enough history.
ADD_CANDIDATES: tuple[str, ...] = (
    "NHPI", "EI_BENEFICIARIES", "INFEXP_CONSENSUS", "INFEXP_BOND", "FAM_IO", "US_GDP", "LABOUR_FORCE", "EMP_MANUF",
)
#: Alternative output gaps replace the baseline gap rather than joining it.
GAP_SWAPS: tuple[str, ...] = ("OUTPUT_GAP_INTEGRATED", "OUTPUT_GAP_EMF")
ALL_SERIES: tuple[str, ...] = BASELINE + ADD_CANDIDATES + GAP_SWAPS

LAGS = 4
WINDOW = 40
DRAWS, BURN = 1000, 500
HORIZONS = tuple(range(1, 9))
SCORE_HORIZONS = (4, 5, 6, 7, 8)
SELECT_END = "2019-12-31"  #: origins up to here select; later origins confirm
BENCH = "random_walk_seasonal"  #: at h>=4 the no-change forecast, the honest yardstick
N_ADVANCE = 3


@dataclass(frozen=True)
class Variant:
    id: str
    variables: tuple[str, ...]
    round: str
    note: str = ""
    target: str = TARGET  #: the scored column; the others are regressors
    out: Path | None = None  #: cache folder (default OUT)
    horizons: tuple[int, ...] = HORIZONS

    @property
    def path(self) -> Path:
        return (self.out or OUT) / f"{self.id}.csv"


def _with(vars_: tuple[str, ...], add: str | None = None, drop: str | None = None,
          swap: tuple[str, str] | None = None) -> tuple[str, ...]:
    out = list(vars_)
    if drop:
        out.remove(drop)
    if swap:
        out[out.index(swap[0])] = swap[1]
    if add:
        out.append(add)
    return tuple(out)


def round1(baseline: tuple[str, ...] = BASELINE, adds: tuple[str, ...] = ADD_CANDIDATES,
           swaps: tuple[str, ...] = GAP_SWAPS, *, target: str = TARGET, out: Path | None = None,
           horizons: tuple[int, ...] = HORIZONS, gap: str = "OUTPUT_GAP") -> list[Variant]:
    """The baseline, drop-one, gap swaps and add-one variants for one target."""
    kw = dict(target=target, out=out, horizons=horizons)
    out_ = [Variant("baseline", baseline, "baseline", "the six-variable model as backtested in September", **kw)]
    out_ += [Variant(f"drop_{v}", _with(baseline, drop=v), "drop-one", f"baseline without {v}", **kw)
             for v in baseline if v != target]
    out_ += [Variant(f"swap_{g}", _with(baseline, swap=(gap, g)), "swap", f"{g} in the activity slot", **kw)
             for g in swaps if gap in baseline]
    out_ += [Variant(f"add_{c}", _with(baseline, add=c), "add-one", f"baseline plus {c}", **kw) for c in adds]
    return out_


def round2(winners: list[Variant], adds: tuple[str, ...] = ADD_CANDIDATES, swaps: tuple[str, ...] = GAP_SWAPS,
           gap: str = "OUTPUT_GAP") -> list[Variant]:
    """Each winner plus one more candidate not already in it; duplicates by variable set dropped."""
    out, seen = [], set()
    for w in winners:
        for c in adds + swaps:
            if c in w.variables:
                continue
            if c in swaps:
                if gap not in w.variables:
                    continue
                vars_ = _with(w.variables, swap=(gap, c))
            else:
                vars_ = _with(w.variables, add=c)
            key = frozenset(vars_)
            if key in seen:
                continue
            seen.add(key)
            out.append(replace(w, id=f"{w.id}+{c}", variables=vars_, round="add-two", note=f"{w.note}, then {c}"))
    return out


def common_panel(cache: dict | None = None) -> pd.DataFrame:
    """Every series the search can use, on the sample where all of them exist."""
    return panel.build_panel(ALL_SERIES, cache=cache)


def spec_for(v: Variant) -> ModelSpec:
    stationary = [s for s in v.variables if s in STATIONARY]
    return ModelSpec(model_id=f"bvar_{v.id}_lags{LAGS}", model_type=ModelType.BVAR,
                     variables=(v.target, *[s for s in v.variables if s != v.target]), lags=LAGS,
                     fit=bvar.make_fit(LAGS, stationary=stationary, horizon=max(v.horizons), draws=DRAWS, burn=BURN))


def run_variant(v, df: pd.DataFrame, force: bool = False, spec_fn=None) -> Path:
    """Backtest one variant on ``df`` (already the common sample) and cache its fold errors.

    ``v`` needs ``.id`` and ``.path``; ``spec_fn(v)`` builds its ModelSpec (default: this module's)."""
    if v.path.exists() and not force:
        return v.path
    spec = (spec_fn or spec_for)(v)
    qr = quick_run(spec, df[list(spec.all_series)], window=WINDOW, horizons=getattr(v, "horizons", HORIZONS),
                   log_path=None, verbose=False)
    print(f"- {v.id}: {qr.result.n_folds_fitted}/{qr.result.n_folds_attempted} folds", flush=True)
    return errors_to_csv(qr, v.path)


def run_all(variants: list, df: pd.DataFrame, jobs: int = 1, force: bool = False, spec_fn=None) -> list[Path]:
    todo = [v for v in variants if force or not v.path.exists()]
    print(f"{len(variants)} variants, {len(todo)} to run, {jobs} process(es)", flush=True)
    if jobs > 1 and todo:
        # One BLAS thread per R process: six processes each grabbing every core
        # run slower than one process alone. Children inherit the environment.
        for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "R_NUM_THREADS"):
            os.environ.setdefault(var, "1")
        with ProcessPoolExecutor(jobs) as pool:
            list(pool.map(run_variant, todo, [df] * len(todo), [force] * len(todo), [spec_fn] * len(todo)))
    else:
        for v in todo:
            run_variant(v, df, force, spec_fn)
    return [v.path for v in variants]


def score(v: Variant) -> dict:
    """Ratios to no-change by horizon on selection and confirmation folds, plus the headline mean over h=4..8."""
    e = errors_from_csv(v.path)
    sel = ratio_from_errors(e, BENCH, end=SELECT_END)
    con = ratio_from_errors(e, BENCH, start=pd.Timestamp(SELECT_END) + pd.Timedelta(days=1))
    allf = ratio_from_errors(e, BENCH)
    n_sel = e[(e.source == "model") & (e.origin <= SELECT_END)].origin.nunique()
    n_con = e[(e.source == "model") & (e.origin > SELECT_END)].origin.nunique()
    hs = sorted(int(h) for h in e["horizon"].unique())
    row = {"variant": v.id, "round": v.round, "n_vars": len(v.variables), "folds_select": n_sel, "folds_confirm": n_con,
           "select_mean_4_8": float(sel.loc[list(SCORE_HORIZONS)].mean()),
           "confirm_mean_4_8": float(con.loc[list(SCORE_HORIZONS)].mean()),
           "all_mean_4_8": float(allf.loc[list(SCORE_HORIZONS)].mean()),
           "all_mean_1_3": float(allf.loc[[1, 2, 3]].mean())}
    if max(hs) >= 12:  # the challenge's three-year horizon, reported beside the pre-registered 4-8 score
        long = [h for h in hs if 4 <= h <= 12]
        row.update({"select_mean_4_12": float(sel.loc[long].mean()), "confirm_mean_4_12": float(con.loc[long].mean()),
                    "all_mean_4_12": float(allf.loc[long].mean())})
    row.update({f"sel_h{h}": float(sel.loc[h]) for h in hs})
    row.update({f"con_h{h}": float(con.loc[h]) for h in hs})
    return row


def score_table(variants: list[Variant]) -> pd.DataFrame:
    df = pd.DataFrame([score(v) for v in variants]).set_index("variant")
    base = df.loc["baseline"] if "baseline" in df.index else None
    if base is not None:
        sel_cols = [f"sel_h{h}" for h in SCORE_HORIZONS]
        df["beats_baseline_every_h4_8"] = (df[sel_cols] < base[sel_cols]).all(axis=1)
        df["vs_baseline_select"] = df["select_mean_4_8"] - base["select_mean_4_8"]
        df["vs_baseline_confirm"] = df["confirm_mean_4_8"] - base["confirm_mean_4_8"]
    return df.sort_values("select_mean_4_8")


def advance(table: pd.DataFrame, variants: list[Variant], n: int = N_ADVANCE) -> list[Variant]:
    """The rule from the assumptions file: beat the baseline at every scoring horizon on the
    selection folds, then take the best ``n`` by mean ratio. Only add-one and swap variants advance."""
    ok = table[(table["round"].isin(["add-one", "swap"])) & table["beats_baseline_every_h4_8"]]
    ids = list(ok.sort_values("select_mean_4_8").index[:n])
    by_id = {v.id: v for v in variants}
    return [by_id[i] for i in ids]
