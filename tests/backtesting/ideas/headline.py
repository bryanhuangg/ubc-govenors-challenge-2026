"""Idea: the same search and grid with total CPI as the scored target.

The challenge asks for "CPI inflation" over three years and the Bank's
target is 2% on total CPI, while the October search and grid scored
CPI-trim. This re-runs both with ``CPI_TOTAL`` as the scored column, CPI-trim
demoted to a candidate like any other, and horizons out to 12 quarters. The
rule is the one in ``notebooks/2026-10-03_assumptions.md`` (its headline
section), fixed before the first run.

    from backtesting.ideas import headline as hl
    df = hl.search_panel()
    r1 = hl.round1(); hl.run_all(r1, df, jobs=6)
    winners = hl.advance(r1)
    r2 = hl.round2(winners); hl.run_all(r2, df, jobs=6)
    cells = hl.grid_cells(r1); hl.run_grid(cells, hl.grid_panel(), jobs=6)
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from helpers import panel

from . import bsvar_grid as bg
from . import variable_search as vs

TARGET = "CPI_TOTAL"
HORIZONS = tuple(range(1, 13))
OUT_SEARCH = vs.REPO / "reports" / "headline_search"
OUT_GRID = vs.REPO / "reports" / "headline_grid"

#: The September six with total CPI in the inflation slot.
BASELINE: tuple[str, ...] = ("CPI_TOTAL", "BCPI", "OUTPUT_GAP", "UNEMP", "POLICY_RATE", "USDCAD")
#: CPI-trim joins the candidates; EI beneficiaries leaves (explosive under the zero own-lag prior, see the assumptions file).
ADD_CANDIDATES: tuple[str, ...] = ("CPI_TRIM", *(c for c in vs.ADD_CANDIDATES if c != "EI_BENEFICIARIES"))
GAP_SWAPS = vs.GAP_SWAPS
SEARCH_SERIES = BASELINE + ADD_CANDIDATES + GAP_SWAPS
GRID_SERIES = ("CPI_TOTAL", "CPI_TRIM", "UNEMP", "POLICY_RATE", "USDCAD", "BCPI", "US_GDP", "INFEXP_CONSENSUS", *bg.ACTIVITY.values())


def search_panel(cache: dict | None = None) -> pd.DataFrame:
    return panel.build_panel(SEARCH_SERIES, cache=cache)


def grid_panel(cache: dict | None = None) -> pd.DataFrame:
    return panel.build_panel(GRID_SERIES, cache=cache)


def round1() -> list[vs.Variant]:
    return vs.round1(BASELINE, ADD_CANDIDATES, GAP_SWAPS, target=TARGET, out=OUT_SEARCH, horizons=HORIZONS)


def round2(winners: list[vs.Variant]) -> list[vs.Variant]:
    return vs.round2(winners, ADD_CANDIDATES, GAP_SWAPS)


def run_all(variants, df: pd.DataFrame, jobs: int = 1, force: bool = False) -> list[Path]:
    return vs.run_all(variants, df, jobs=jobs, force=force)


def advance(r1: list[vs.Variant]) -> list[vs.Variant]:
    return vs.advance(vs.score_table(r1), r1)


def trim_earns_a_slot(r1: list[vs.Variant]) -> bool:
    """The pre-registered test for keeping CPI-trim in the structural grid's inflation block."""
    t = vs.score_table(r1)
    return bool(t.loc["add_CPI_TRIM", "beats_baseline_every_h4_8"]) if "add_CPI_TRIM" in t.index else False


def inflation_block(r1: list[vs.Variant]) -> tuple[str, ...]:
    """Trim before total when trim stays in: underlying inflation first, the noisier headline after it."""
    return ("CPI_TRIM", "CPI_TOTAL") if trim_earns_a_slot(r1) else ("CPI_TOTAL",)


def grid_cells(r1: list[vs.Variant]) -> list[bg.GridVariant]:
    inflation = inflation_block(r1)
    kw = dict(inflation=inflation, target=TARGET, out=OUT_GRID, horizons=HORIZONS)
    return bg.grid(**kw) + bg.bvar_comparisons(**kw)


def run_grid(cells: list[bg.GridVariant], df: pd.DataFrame, jobs: int = 1, force: bool = False) -> list[Path]:
    return vs.run_all(cells, df, jobs=jobs, force=force, spec_fn=bg.spec_for)


def score_table(variants) -> pd.DataFrame:
    return vs.score_table(variants)


def grid_table(cells: list[bg.GridVariant]) -> pd.DataFrame:
    return bg.score_table(cells)
