"""Candidate idea: a six-variable structural BVAR for the policy presentation.

Six slots, each with the options the team wants robustness-tested:

    commodity   BCPI            or  BCPI_ENERGY (the oil-price option)
    inflation   CPI_TRIM        or  CPI_TOTAL   (core for the baseline, total for risk scenarios)
    labour      UNEMP
    rate        POLICY_RATE     or  GOC_2Y / GOC_10Y
    activity    OUTPUT_GAP      or  GDP_GROWTH
    fx          USDCAD          or  CEER

Every combination is a ModelSpec built by :func:`build_spec`, estimated by
``backtesting.engine.bvar`` (Minnesota prior, Cholesky identification) and
scored by the framework's rolling backtest. :func:`run_grid` runs a whole
grid on one common sample; :func:`summarize` and :func:`option_effects` turn
the log rows into "does option A beat option B, holding the rest fixed".

Structural ordering (slow to fast): commodity, activity, labour, inflation,
rate, fx. Commodity prices are block exogenous by default: Canada is a small
open economy and does not move world commodity prices.

The notebook ``notebooks/sbvar_prototype.ipynb`` is the worked run.
"""

from __future__ import annotations

import itertools
from typing import Iterable, Mapping, Sequence

import pandas as pd

from helpers import panel as panel_mod

from .. import DataConfig, ModelSpec, ModelType, RunConfig, run_model_tests
from ..engine.bvar import make_fit

SLOT_OPTIONS: dict[str, tuple[str, ...]] = {
    "commodity": ("BCPI", "BCPI_ENERGY"),
    "inflation": ("CPI_TRIM", "CPI_TOTAL"),
    "labour": ("UNEMP",),
    "rate": ("POLICY_RATE", "GOC_2Y", "GOC_10Y"),
    "activity": ("OUTPUT_GAP", "GDP_GROWTH"),
    "fx": ("USDCAD", "CEER"),
}

#: Structural ordering, by slot, slowest-moving first.
ORDER: tuple[str, ...] = ("commodity", "activity", "labour", "inflation", "rate", "fx")

BASELINE: dict[str, str] = {
    "commodity": "BCPI", "inflation": "CPI_TRIM", "labour": "UNEMP",
    "rate": "POLICY_RATE", "activity": "OUTPUT_GAP", "fx": "USDCAD",
}
#: The risk-scenario variant: total CPI and the energy sub-index, so an oil
#: shock has a direct channel into the inflation measure being forecast.
RISK: dict[str, str] = {**BASELINE, "commodity": "BCPI_ENERGY", "inflation": "CPI_TOTAL"}

DEFAULT_LAGS = 4

#: Prior mean of each variable's own first lag, by slot. Commodity prices and
#: the exchange rate are (log) levels, so a random walk; interest rates close
#: to one; inflation rates, the output gap and the unemployment rate are
#: stationary, so well below one. A random-walk prior on the stationary
#: series (delta = 1 everywhere) let the model extrapolate drifts and doubled
#: the 8-quarter RMSFE in the first backtests, which is why this exists.
SLOT_DELTA: dict[str, float] = {
    "commodity": 1.0, "fx": 1.0, "rate": 0.9, "inflation": 0.3, "activity": 0.5, "labour": 0.8,
}
#: Overall tightness and lag decay. `delta` is filled in per choice from
#: SLOT_DELTA by :func:`build_spec` unless the caller's prior sets it.
DEFAULT_PRIOR: dict[str, object] = {"lam": 0.1, "decay": 1.0}


def prior_for(choice: Mapping[str, str], prior: Mapping[str, object] | None = None) -> dict[str, object]:
    """The prior dict for one choice: DEFAULT_PRIOR (or ``prior``) with
    ``delta`` expanded from slots to the choice's variable names."""
    out = dict(DEFAULT_PRIOR if prior is None else prior)
    delta = out.get("delta", SLOT_DELTA)
    if isinstance(delta, Mapping) and set(delta) & set(SLOT_DELTA):
        out["delta"] = {choice[s]: float(d) for s, d in delta.items() if s in choice}
    return out

#: Benchmarks worth comparing against until the MPR file exists.
GRID_BENCHMARKS: tuple[str, ...] = ("random_walk_seasonal", "rolling_window_average", "ar_p")


# ---------------------------------------------------------------------------
# Specs
# ---------------------------------------------------------------------------


def choice_id(choice: Mapping[str, str]) -> str:
    """A compact, stable identifier for one slot -> series choice."""
    return "_".join(choice[s].lower() for s in ORDER)


def ordering(choice: Mapping[str, str]) -> tuple[str, ...]:
    """The structural ordering for a choice: series names in ORDER order."""
    return tuple(choice[s] for s in ORDER)


def variables(choice: Mapping[str, str], target_slot: str = "inflation") -> tuple[str, ...]:
    """Variable tuple for a ModelSpec: the target first (the framework
    forecasts ``variables[0]``), the rest in structural order."""
    target = choice[target_slot]
    rest = [v for v in ordering(choice) if v != target]
    return (target, *rest)


def build_spec(
    choice: Mapping[str, str],
    *,
    lags: int = DEFAULT_LAGS,
    prior: Mapping[str, object] | None = None,
    block_exogenous: bool = True,
    target_slot: str = "inflation",
    model_id: str | None = None,
    notes: str = "",
) -> ModelSpec:
    """A ModelSpec for one slot choice.

    ``target_slot`` picks which slot's series the backtester scores; the
    structural ordering is the same whichever slot is the target.
    """
    prior = prior_for(choice, prior)
    ordr = ordering(choice)
    block = (choice["commodity"],) if block_exogenous else ()
    tag = prior["lam"] if isinstance(prior["lam"], str) else f"{prior['lam']:g}"
    mid = model_id or (
        f"sbvar_{choice_id(choice)}_l{lags}_lam{tag}"
        + ("" if block_exogenous else "_noblock")
        + ("" if target_slot == "inflation" else f"_tgt-{choice[target_slot].lower()}")
    )
    return ModelSpec(
        model_id=mid,
        model_type=ModelType.SBVAR,
        variables=variables(choice, target_slot),
        lags=lags,
        fit=make_fit(lags, prior, ordering=ordr, block_exogenous=block),
        ordering=ordr,
        prior=prior,
        notes=notes or f"six-slot SBVAR; block_exogenous={block}",
    )


def grid(slot_options: Mapping[str, Sequence[str]] = SLOT_OPTIONS) -> list[dict[str, str]]:
    """Every slot combination, as a list of choice dicts."""
    slots = list(slot_options)
    return [dict(zip(slots, combo)) for combo in itertools.product(*(slot_options[s] for s in slots))]


def all_series(choices: Iterable[Mapping[str, str]]) -> list[str]:
    """Every distinct series name used by a set of choices."""
    seen: dict[str, None] = {}
    for c in choices:
        for v in c.values():
            seen.setdefault(v, None)
    return list(seen)


# ---------------------------------------------------------------------------
# Running
# ---------------------------------------------------------------------------


def grid_run_config(log_path: str, *, window: int = 40, **overrides) -> RunConfig:
    """Rolling backtest only, three naive benchmarks, 10-year window by
    default (a 6-variable BVAR(4) has 25 coefficients per equation; the
    framework's 20-quarter default is too short for it even with shrinkage)."""
    kw = dict(benchmarks=GRID_BENCHMARKS, test_methods=("rolling_backtest",), window=window, log_path=log_path)
    kw.update(overrides)
    return RunConfig(**kw)


def run_grid(
    choices: Sequence[Mapping[str, str]],
    run_config: RunConfig,
    *,
    cache: dict[str, pd.Series],
    start: str | None = None,
    end: str | None = None,
    common_sample: bool = True,
    lags: int = DEFAULT_LAGS,
    prior: Mapping[str, object] | None = None,
    block_exogenous: bool = True,
    target_slot: str = "inflation",
    verbose: bool = True,
) -> pd.DataFrame:
    """Backtest every choice and return the concatenated log rows, tagged
    with the choice's slot values so they can be grouped.

    ``common_sample=True`` trims every spec to the window where *all* series
    in the grid are available, so option comparisons are like for like.
    """
    if common_sample:
        full = panel_mod.build_panel(all_series(choices), start=start, end=end, cache=cache)
        start, end = str(full.index.min().date()), str(full.index.max().date())
        if verbose:
            print(f"common sample: {start} to {end} ({len(full)} quarters)")

    frames = []
    for i, choice in enumerate(choices, 1):
        spec = build_spec(choice, lags=lags, prior=prior, block_exogenous=block_exogenous, target_slot=target_slot)
        df = panel_mod.build_panel(spec.variables, start=start, end=end, cache=cache)
        if verbose:
            print(f"[{i}/{len(choices)}] {spec.model_id}  ({len(df)} quarters)")
        rows = run_model_tests(spec, DataConfig(panel=df), run_config)
        for slot in ORDER:
            rows[slot] = choice[slot]
        frames.append(rows)
    return pd.concat(frames, ignore_index=True)


# ---------------------------------------------------------------------------
# Reading results
# ---------------------------------------------------------------------------


def summarize(rows: pd.DataFrame, *, benchmark: str = "ar_p", horizons: Sequence[int] = (1, 4, 8)) -> pd.DataFrame:
    """One line per model: RMSFE skill ratios against ``benchmark`` at the
    chosen horizons (below 1 beats it), the pooled-RMSE ratio, the DM
    p-value at the longest horizon, plus the RMSFE in the target's own units
    and its ratio to the no-change forecast at horizons 4 and 8.

    The no-change columns come from the framework's ``random_walk_seasonal``
    benchmark, which at horizons 4 and 8 forecasts the last observation. It is
    the benchmark inflation models find hardest to beat; the AR(4) on a short
    window is weak at long horizons, so ratios against it flatter every spec.
    """
    slots = [s for s in ORDER if s in rows.columns]
    rb = rows[rows.test_method == "rolling_backtest"]
    keys = ["model_id", *slots]
    out = rb[keys].drop_duplicates().set_index("model_id")

    rmsfe = rb[(rb.metric_name == "RMSFE") & (rb.benchmark == benchmark)]
    for h in horizons:
        col = rmsfe[rmsfe.horizon == h].set_index("model_id")["ratio_value"]
        out[f"rmsfe_ratio_h{h}"] = col
    pooled = rb[(rb.metric_name == "RMSE") & (rb.benchmark == benchmark)].set_index("model_id")["ratio_value"]
    out["rmse_ratio_pooled"] = pooled
    dm = rb[(rb.metric_name == "DM_pvalue") & (rb.benchmark == benchmark) & (rb.horizon == max(horizons))]
    out[f"dm_p_h{max(horizons)}"] = dm.set_index("model_id")["metric_value"]
    nochange = rb[(rb.metric_name == "RMSFE") & (rb.benchmark == "random_walk_seasonal")]
    for h in (4, 8):
        sub = nochange[nochange.horizon == h].set_index("model_id")
        out[f"rmsfe_h{h}_pp"] = sub["metric_value"]
        out[f"vs_nochange_h{h}"] = sub["ratio_value"]
    failed = rb[rb.metric_name.isin(["TEST_METHOD_FAILED", "NO_VALID_FOLDS"])].set_index("model_id")["metric_name"]
    if len(failed):
        out["status"] = failed.reindex(out.index).fillna("ok")
    return out.sort_values("rmse_ratio_pooled")


def option_effects(
    summary: pd.DataFrame, metric: str = "rmse_ratio_pooled", *, target_slot: str | None = "inflation"
) -> pd.DataFrame:
    """For every slot with more than one option: the mean skill ratio of each
    option across all specs, and the share of head-to-head comparisons it
    wins holding every other slot fixed.

    Robustness in one table: an option whose win rate is near 1 helps in
    every configuration, near 0.5 it does not matter, near 0 it hurts. Read
    it with the mean ratios: a 90% win rate on a 0.01 gap is a consistent
    but immaterial edge.

    The slot whose options *are* the forecast target (``target_slot``) is
    left out, because swapping CPI-trim for total CPI changes the series
    being scored and its benchmarks, so those specs are not comparable head
    to head. Pass ``target_slot=None`` to include it anyway.
    """
    slots = [
        s for s in ORDER
        if s in summary.columns and summary[s].nunique() > 1 and s != target_slot
    ]
    recs = []
    for slot in slots:
        others = [s for s in ORDER if s in summary.columns and s != slot]
        for opt in summary[slot].unique():
            mine = summary[summary[slot] == opt]
            wins, comps = 0, 0
            for _, r in mine.iterrows():
                mask = (summary[slot] != opt)
                for o in others:
                    mask &= summary[o] == r[o]
                rivals = summary[mask][metric].dropna()
                comps += len(rivals)
                wins += int((r[metric] < rivals).sum())
            recs.append({
                "slot": slot, "option": opt, "n_specs": len(mine),
                f"mean_{metric}": mine[metric].mean(),
                f"best_{metric}": mine[metric].min(),
                "win_rate": wins / comps if comps else float("nan"),
            })
    return pd.DataFrame(recs).set_index(["slot", "option"])
