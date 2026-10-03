"""The model search behind ``notebooks/2026-10-03_model_search.ipynb``, for both inflation targets.

One configuration per target, built on the two engines in this package:
``variable_search`` (the greedy search over variables, BVAR(4)) and
``bsvar_grid`` (the structural grid). Both targets use the same sample
(1996Q2-2026Q1 for the search, 1997Q1-2026Q1 for the grid), the same
candidates, horizons 1 to 12 and the scoring rule fixed in
``notebooks/2026-10-03_assumptions.md``, so every table in the notebook is
like for like.

    from backtesting.ideas import final_search as fs
    cfg = fs.CONFIGS["CPI_TOTAL"]
    r1 = fs.round1(cfg); fs.run(r1, fs.search_panel(), jobs=6)
    winners = fs.advance(r1); r2 = fs.round2(cfg, winners); fs.run(r2, ...)
    cells = fs.grid_cells(cfg, r1); fs.run_grid(cells, fs.grid_panel(), jobs=6)

Caches live under ``reports/model_search/<target>_search/`` and
``<target>_grid/``; a notebook re-scores from them without re-estimating.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from helpers import panel

from . import bsvar_grid as bg
from . import variable_search as vs

OUT = vs.REPO / "reports" / "model_search"
HORIZONS = tuple(range(1, 13))  #: the challenge's three-year projection
#: The search's candidates minus EI beneficiaries (explosive under the zero own-lag prior; see the assumptions file).
ADD_CANDIDATES: tuple[str, ...] = tuple(c for c in vs.ADD_CANDIDATES if c != "EI_BENEFICIARIES")
GAP_SWAPS = vs.GAP_SWAPS
CORE: tuple[str, ...] = ("BCPI", "OUTPUT_GAP", "UNEMP", "POLICY_RATE", "USDCAD")


@dataclass(frozen=True)
class Config:
    target: str  #: the scored inflation series
    other: str  #: the other inflation series, offered as a candidate
    label: str

    @property
    def baseline(self) -> tuple[str, ...]:
        return (self.target, *CORE)

    @property
    def adds(self) -> tuple[str, ...]:
        return (self.other, *ADD_CANDIDATES)

    @property
    def out_search(self) -> Path:
        return OUT / f"{self.target.lower()}_search"

    @property
    def out_grid(self) -> Path:
        return OUT / f"{self.target.lower()}_grid"


CONFIGS = {
    "CPI_TRIM": Config("CPI_TRIM", "CPI_TOTAL", "CPI-trim (underlying inflation, what the Bank reads)"),
    "CPI_TOTAL": Config("CPI_TOTAL", "CPI_TRIM", "total CPI (the inflation target and the MPR projection)"),
}

SEARCH_SERIES = ("CPI_TRIM", "CPI_TOTAL", *CORE, *ADD_CANDIDATES, *GAP_SWAPS)
GRID_SERIES = ("CPI_TRIM", "CPI_TOTAL", "UNEMP", "POLICY_RATE", "USDCAD", "BCPI", "US_GDP", "INFEXP_CONSENSUS", *bg.ACTIVITY.values())


def search_panel(cache: dict | None = None) -> pd.DataFrame:
    return panel.build_panel(SEARCH_SERIES, cache=cache)


def grid_panel(cache: dict | None = None) -> pd.DataFrame:
    return panel.build_panel(GRID_SERIES, cache=cache)


def round1(cfg: Config) -> list[vs.Variant]:
    return vs.round1(cfg.baseline, cfg.adds, GAP_SWAPS, target=cfg.target, out=cfg.out_search, horizons=HORIZONS)


def round2(cfg: Config, winners: list[vs.Variant]) -> list[vs.Variant]:
    return vs.round2(winners, cfg.adds, GAP_SWAPS)


def advance(r1: list[vs.Variant]) -> list[vs.Variant]:
    return vs.advance(vs.score_table(r1), r1)


def pick(table: pd.DataFrame) -> str:
    """The rule: lowest selection score among swap/add variants that beat the baseline at every
    scoring horizon AND still beat it on the confirmation folds; otherwise the baseline stands."""
    cands = table[table["round"].isin(["swap", "add-one", "add-two"])]
    base = table.loc["baseline"]
    ok = cands[cands["beats_baseline_every_h4_8"] & (cands["confirm_mean_4_8"] < base["confirm_mean_4_8"])]
    return ok.index[0] if len(ok) else "baseline"


def other_earns_a_slot(cfg: Config, r1: list[vs.Variant]) -> bool:
    """Whether the other inflation series passes the advancement test; decides the grid's inflation block."""
    t = vs.score_table(r1)
    key = f"add_{cfg.other}"
    return bool(t.loc[key, "beats_baseline_every_h4_8"]) if key in t.index else False


def inflation_block(cfg: Config, r1: list[vs.Variant]) -> tuple[str, ...]:
    """Trim before total when both are in: underlying inflation first, the noisier headline after it."""
    if not other_earns_a_slot(cfg, r1):
        return (cfg.target,)
    return ("CPI_TRIM", "CPI_TOTAL")


def grid_cells(cfg: Config, r1: list[vs.Variant]) -> list[bg.GridVariant]:
    kw = dict(inflation=inflation_block(cfg, r1), target=cfg.target, out=cfg.out_grid, horizons=HORIZONS)
    return bg.grid(**kw) + bg.bvar_comparisons(**kw)


def grid_pick(table: pd.DataFrame, reference: str = bg.REFERENCE) -> str:
    g = table[table.estimator == "bsvars"]
    ref = table.loc[reference]
    ok = g[g["beats_reference_every_h4_8"] & (g["confirm_mean_4_8"] < ref["confirm_mean_4_8"])]
    return ok.index[0] if len(ok) else reference


def run(variants, df: pd.DataFrame, jobs: int = 1, force: bool = False) -> list[Path]:
    return vs.run_all(variants, df, jobs=jobs, force=force)


def run_grid(cells, df: pd.DataFrame, jobs: int = 1, force: bool = False) -> list[Path]:
    return vs.run_all(cells, df, jobs=jobs, force=force, spec_fn=bg.spec_for)


# --- the rate-slot check -----------------------------------------------------------

RATE_OUT = OUT / "rate_slot"
RATE_STATIONARY = frozenset({"TERM_SPREAD"})


def rate_slot_cells(target: str = "CPI_TRIM") -> list[vs.Variant]:
    """Policy rate against the 2- and 10-year yields and a term spread, in the BVAR(4) with expectations,
    on the 2001 sample the yields allow. ``TERM_SPREAD`` is GOC_10Y minus POLICY_RATE, added to the panel
    by :func:`rate_panel`."""
    core = ("BCPI", "OUTPUT_GAP_INTEGRATED", "UNEMP", target, "INFEXP_CONSENSUS", "USDCAD")
    kw = dict(target=target, out=RATE_OUT, horizons=vs.HORIZONS)
    return [
        vs.Variant("rate_policy_rate", (*core, "POLICY_RATE"), "rate-slot", "policy rate (the current slot)", **kw),
        vs.Variant("rate_goc10y", (*core, "GOC_10Y"), "rate-slot", "10-year yield instead", **kw),
        vs.Variant("rate_goc2y", (*core, "GOC_2Y"), "rate-slot", "2-year yield instead", **kw),
        vs.Variant("rate_policy_plus_spread", (*core, "POLICY_RATE", "TERM_SPREAD"), "rate-slot", "policy rate plus the 10-year term spread", **kw),
    ]


def rate_panel(cache: dict | None = None) -> pd.DataFrame:
    df = panel.build_panel(["BCPI", "OUTPUT_GAP_INTEGRATED", "UNEMP", "CPI_TRIM", "INFEXP_CONSENSUS", "USDCAD",
                            "POLICY_RATE", "GOC_10Y", "GOC_2Y"], cache=cache)
    df["TERM_SPREAD"] = df["GOC_10Y"] - df["POLICY_RATE"]
    return df


def rate_spec(v: vs.Variant):
    from backtesting import ModelSpec, ModelType
    from models import bvar
    stationary = [s for s in v.variables if s in vs.STATIONARY or s in RATE_STATIONARY]
    variables = (v.target, *[s for s in v.variables if s != v.target])
    return ModelSpec(model_id=f"bvar_{v.id}", model_type=ModelType.BVAR, variables=variables, lags=vs.LAGS,
                     fit=bvar.make_fit(vs.LAGS, stationary=stationary, horizon=max(v.horizons), draws=vs.DRAWS, burn=vs.BURN))


def run_rate_slot(df: pd.DataFrame, jobs: int = 1) -> pd.DataFrame:
    cells = rate_slot_cells()
    vs.run_all(cells, df, jobs=jobs, spec_fn=rate_spec)
    return pd.DataFrame([vs.score(c) for c in cells]).set_index("variant")
