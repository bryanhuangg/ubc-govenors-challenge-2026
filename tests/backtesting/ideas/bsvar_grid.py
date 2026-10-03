"""Idea: the structural model's own grid, in the estimator we will present.

The October variable search ranked variable sets under the reduced-form
BVAR. This runs the finalists in bsvars, the estimator behind the structural
story, over the dimensions the search left fixed and that have real upside
on a 40-quarter window:

- activity slot: the integrated output gap (best in the search, but it only
  updates with each MPR), quarterly GDP growth (one quarter fresher) or the
  log level of monthly GDP (fresher still; the no-lag proxy)
- expectations: with or without Consensus 2-3 year CPI expectations
- lags: 2 or 4
- foreign block: BCPI endogenous and ordered first (September's setup), BCPI
  exogenous, or BCPI and US GDP exogenous (the X in SVAR-X; exogenous series
  are held at their last value over the forecast horizon)

36 bsvars variants plus the two BVAR(4) comparisons, all on one common
sample, scored by the rule in ``notebooks/2026-10-03_assumptions.md``.

    from backtesting.ideas import bsvar_grid as bg
    df = bg.common_panel()
    bg.run_all(bg.grid(), df, jobs=6)
    bg.score_table(bg.grid())
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from pathlib import Path

import pandas as pd

from backtesting import ModelSpec, ModelType
from helpers import panel
from models import bsvars, bvar

from . import variable_search as vs

OUT = vs.REPO / "reports" / "bsvar_grid"

TARGET = "CPI_TRIM"
ACTIVITY = {"gap": "OUTPUT_GAP_INTEGRATED", "gdpq": "GDP_GROWTH", "gdpm": "GDP_MONTHLY"}
EXPECTATIONS = {"noexp": (), "exp": ("INFEXP_CONSENSUS",)}
LAG_CHOICES = (2, 4)
#: name -> (endogenous foreign series ordered first, exogenous series)
FOREIGN = {"endo": (("BCPI",), ()), "exo": ((), ("BCPI",)), "exous": ((), ("BCPI", "US_GDP"))}
STATIONARY = frozenset({"OUTPUT_GAP_INTEGRATED", "GDP_GROWTH", "UNEMP", "CPI_TRIM", "CPI_TOTAL", "INFEXP_CONSENSUS"})
ALL_SERIES = ("CPI_TRIM", "UNEMP", "POLICY_RATE", "USDCAD", "BCPI", "US_GDP", "INFEXP_CONSENSUS", *ACTIVITY.values())
REFERENCE = "gap_noexp_p4_endo"  #: the September six-variable SBVAR, gap swapped for the integrated one

WINDOW, DRAWS, BURN, HORIZONS = vs.WINDOW, vs.DRAWS, vs.BURN, vs.HORIZONS


@dataclass(frozen=True)
class GridVariant:
    id: str
    variables: tuple[str, ...]  #: endogenous, in structural order
    exogenous: tuple[str, ...]
    lags: int
    estimator: str  #: "bsvars" or "bvar"
    round: str = "grid"
    note: str = ""
    target: str = TARGET
    out: Path | None = None
    horizons: tuple[int, ...] = HORIZONS

    @property
    def path(self) -> Path:
        return (self.out or OUT) / f"{self.id}.csv"

    @property
    def latest_quarter_series(self) -> str:
        """The series that pins how recent the live forecast origin can be."""
        return "OUTPUT_GAP_INTEGRATED" if "OUTPUT_GAP_INTEGRATED" in self.variables else "GDP_GROWTH" if "GDP_GROWTH" in self.variables else "monthly"


def _order(activity: str, expectations: tuple[str, ...], foreign_endo: tuple[str, ...],
           inflation: tuple[str, ...] = ("CPI_TRIM",)) -> tuple[str, ...]:
    """Slow to fast: foreign prices, activity, labour, inflation, expectations, policy, exchange rate."""
    return (*foreign_endo, activity, "UNEMP", *inflation, *expectations, "POLICY_RATE", "USDCAD")


def grid(*, inflation: tuple[str, ...] = ("CPI_TRIM",), target: str = TARGET, out: Path | None = None,
         horizons: tuple[int, ...] = HORIZONS) -> list[GridVariant]:
    """``inflation`` is the inflation block in structural order; ``target`` the scored one."""
    kw = dict(target=target, out=out, horizons=horizons)
    out_ = []
    for (a, act), (e, exp), p, (f, (endo, exo)) in product(ACTIVITY.items(), EXPECTATIONS.items(), LAG_CHOICES, FOREIGN.items()):
        out_.append(GridVariant(f"{a}_{e}_p{p}_{f}", _order(act, exp, endo, inflation), exo, p, "bsvars",
                                note=f"activity {act}, {'with' if exp else 'no'} expectations, {p} lags, foreign block {f}", **kw))
    return out_


def bvar_comparisons(*, inflation: tuple[str, ...] = ("CPI_TRIM",), target: str = TARGET, out: Path | None = None,
                     horizons: tuple[int, ...] = HORIZONS) -> list[GridVariant]:
    """The reduced-form BVAR(4) on the same sample: the search's baseline, its winner, and the winner with each gap-free activity measure."""
    kw = dict(target=target, out=out, horizons=horizons)
    exp = ("INFEXP_CONSENSUS",)
    return [
        GridVariant("bvar_gap_noexp_p4", _order("OUTPUT_GAP_INTEGRATED", (), ("BCPI",), inflation), (), 4, "bvar", "bvar", "BVAR(4), six variables", **kw),
        GridVariant("bvar_gap_exp_p4", _order("OUTPUT_GAP_INTEGRATED", exp, ("BCPI",), inflation), (), 4, "bvar", "bvar", "BVAR(4), the search's winner", **kw),
        GridVariant("bvar_gdpq_exp_p4", _order("GDP_GROWTH", exp, ("BCPI",), inflation), (), 4, "bvar", "bvar", "BVAR(4), winner with quarterly GDP growth in the activity slot", **kw),
        GridVariant("bvar_gdpm_exp_p4", _order("GDP_MONTHLY", exp, ("BCPI",), inflation), (), 4, "bvar", "bvar", "BVAR(4), winner with monthly GDP in the activity slot", **kw),
    ]


def common_panel(cache: dict | None = None) -> pd.DataFrame:
    return panel.build_panel(ALL_SERIES, cache=cache)


def spec_for(v: GridVariant) -> ModelSpec:
    stationary = [s for s in v.variables if s in STATIONARY]
    variables = (v.target, *[s for s in v.variables if s != v.target])
    horizon = max(v.horizons)
    if v.estimator == "bvar":
        return ModelSpec(model_id=f"bvar_{v.id}", model_type=ModelType.BVAR, variables=variables, lags=v.lags,
                         fit=bvar.make_fit(v.lags, stationary=stationary, horizon=horizon, draws=DRAWS, burn=BURN))
    fit = bsvars.make_fit(v.lags, ordering=v.variables, stationary=stationary, exogenous=v.exogenous,
                          horizon=horizon, draws=DRAWS, burn=BURN)
    if v.exogenous:
        # ModelSpec allows an ordering only on SVAR/SBVAR and exogenous only on VARX; the fit
        # closure carries the structural ordering, so the spec is declared as a VARX.
        return ModelSpec(model_id=f"sbvarx_{v.id}", model_type=ModelType.VARX, variables=variables,
                         exogenous=v.exogenous, lags=v.lags, fit=fit)
    return ModelSpec(model_id=f"sbvar_{v.id}", model_type=ModelType.SBVAR, variables=variables, lags=v.lags,
                     ordering=v.variables, fit=fit)


def run_all(variants: list[GridVariant], df: pd.DataFrame, jobs: int = 1, force: bool = False) -> list[Path]:
    return vs.run_all(variants, df, jobs=jobs, force=force, spec_fn=spec_for)


def score_table(variants: list[GridVariant], reference: str = REFERENCE) -> pd.DataFrame:
    df = pd.DataFrame([vs.score(v) for v in variants]).set_index("variant")
    meta = pd.DataFrame({v.id: {"activity": v.latest_quarter_series, "lags": v.lags, "estimator": v.estimator,
                                "exogenous": "+".join(v.exogenous) or "none",
                                "expectations": "INFEXP_CONSENSUS" in v.variables} for v in variants}).T
    df = meta.join(df)
    if reference in df.index:
        ref = df.loc[reference]
        sel_cols = [f"sel_h{h}" for h in vs.SCORE_HORIZONS]
        df["beats_reference_every_h4_8"] = (df[sel_cols] < ref[sel_cols]).all(axis=1)
        df["vs_reference_select"] = df["select_mean_4_8"] - ref["select_mean_4_8"]
        df["vs_reference_confirm"] = df["confirm_mean_4_8"] - ref["confirm_mean_4_8"]
    return df.sort_values("select_mean_4_8")
