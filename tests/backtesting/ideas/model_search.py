"""The model search behind ``notebooks/2026-10-03_model_search.ipynb``: every tracker series as a
seventh variable, for both inflation targets, then pairs, then the pick.

One configuration per target, built on the engine in ``variable_search`` (the greedy search over
variables in a BVAR(4)). Both targets use the same samples, the same candidates, horizons 1 to 12 and
the scoring rule fixed in ``notebooks/2026-10-03_assumptions.md``, so every table in the notebook is
like for like.

    from backtesting.ideas import model_search as fs
    cfg = fs.CONFIGS["CPI_TOTAL"]
    df = fs.panel("A")
    r1 = fs.round1(cfg, "A"); fs.run(r1, df, jobs=8)
    winners = fs.advance(r1); r2 = fs.round2(cfg, winners); fs.run(r2, df, jobs=8)
    fs.pick(vs.score_table(r1 + r2))

Caches live under ``reports/model_search/<target>_round1_<group>/`` and ``<target>_round2/``; a
notebook re-scores from them without re-estimating. Delete a folder to re-run that part.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from backtesting import ModelSpec, ModelType
from helpers import panel
from models import bsvars

from . import variable_search as vs

OUT = vs.REPO / "reports" / "model_search"
HORIZONS = tuple(range(1, 13))  #: the challenge's three-year projection
CORE: tuple[str, ...] = ("BCPI", "OUTPUT_GAP", "UNEMP", "POLICY_RATE", "USDCAD")  #: the September model minus its inflation series

#: Every screened tracker series with enough history, by the sample it allows. Group A runs on the
#: 1998Q1 sample (GSCPI, SEPH wages and EI start in 1998); group B on the 2001Q1 sample (yields, BOS intensity).
#: Not here: job vacancies, condo prices, BOS hiring (2015-17), the real-time MPR gap (2011), the LMI (2003),
#: wage-common (stopped 2024), the OECD producer prices on FRED (stale).
GROUP_A: tuple[str, ...] = (
    "NHPI", "INFEXP_CONSENSUS", "INFEXP_BOND", "FAM_IO", "US_GDP", "LABOUR_FORCE", "EMP_MANUF", "EI_BENEFICIARIES",
    "GSCPI", "BRENT", "BCPI_ENERGY", "GRACE", "GDP_GROWTH", "GDP_MONTHLY", "OUTPUT_GAP_INTEGRATED", "OUTPUT_GAP_EMF",
    "WAGE_SEPH", "WAGE_LFS_MICRO", "WAGE_LFS", "ULC_BUSINESS", "ULC_TOTAL", "IPPI", "POPULATION",
    "LT_UNEMP_SHARE", "UNEMP_ON", "UNEMP_QC", "EMP_RATE_PRIME", "PARTICIPATION", "BOS_LABOUR_SHORTAGE",
)
GROUP_B: tuple[str, ...] = (
    "GOC_2Y", "GOC_5Y", "GOC_10Y", "GOC_LONG", "MKT_1Y3Y", "MKT_10Y_PLUS", "CEER", "BOS_LABOUR_SHORTAGE_INTENSITY",
)
GROUPS = {"A": GROUP_A, "B": GROUP_B}


@dataclass(frozen=True)
class Config:
    target: str  #: the scored inflation series
    other: str  #: the other inflation series, offered as a candidate
    label: str

    @property
    def baseline(self) -> tuple[str, ...]:
        return (self.target, *CORE)

    def adds(self, group: str) -> tuple[str, ...]:
        return (self.other, *GROUPS[group]) if group == "A" else GROUPS[group]

    def out(self, part: str) -> Path:
        return OUT / f"{self.target.lower()}_{part}"


CONFIGS = {
    "CPI_TRIM": Config("CPI_TRIM", "CPI_TOTAL", "CPI-trim (underlying inflation, what the Bank reads)"),
    "CPI_TOTAL": Config("CPI_TOTAL", "CPI_TRIM", "total CPI (the inflation target and the MPR projection)"),
}


def panel_series(group: str) -> tuple[str, ...]:
    return ("CPI_TRIM", "CPI_TOTAL", *CORE, *GROUPS[group])


def panel_for(group: str, cache: dict | None = None, refresh: bool = False) -> pd.DataFrame:
    """The group's panel, read from ``reports/model_search/panel_<group>.csv`` when it exists so a re-run
    of the notebook does not depend on StatCan and Valet answering; ``refresh=True`` fetches again."""
    path = OUT / f"panel_{group}.csv"
    if path.exists() and not refresh:
        return pd.read_csv(path, index_col=0, parse_dates=True)
    df = panel.build_panel(panel_series(group), cache=cache)
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(path)
    return df


def round1(cfg: Config, group: str) -> list[vs.Variant]:
    """The baseline plus each series in the group added as a seventh variable."""
    kw = dict(target=cfg.target, out=cfg.out(f"round1_{group.lower()}"), horizons=HORIZONS)
    cells = [vs.Variant("baseline", cfg.baseline, "baseline", "the six-variable September model", **kw)]
    cells += [vs.Variant(f"add_{c}", vs._with(cfg.baseline, add=c), "add-one", f"baseline plus {c}", **kw)
              for c in cfg.adds(group)]
    return cells


def advance(r1: list[vs.Variant]) -> list[vs.Variant]:
    """Beat the baseline at every scoring horizon on the selection folds; best three by mean ratio."""
    return vs.advance(vs.score_table(r1), r1)


def round2(cfg: Config, winners: list[vs.Variant]) -> list[vs.Variant]:
    """Each winner plus one more group-A candidate; cached under its own folder."""
    cells = vs.round2(winners, cfg.adds("A"), swaps=())
    from dataclasses import replace
    return [replace(c, out=cfg.out("round2")) for c in cells]


def pick(table: pd.DataFrame) -> str:
    """The rule: lowest selection score among add variants that beat the baseline at every scoring
    horizon AND still beat it on the confirmation folds; otherwise the baseline stands."""
    cands = table[table["round"].isin(["add-one", "add-two"])]
    base = table.loc["baseline"]
    ok = cands[cands["beats_baseline_every_h4_8"] & (cands["confirm_mean_4_8"] < base["confirm_mean_4_8"])]
    return ok.index[0] if len(ok) else "baseline"


def run(variants, df: pd.DataFrame, jobs: int = 1, force: bool = False) -> list[Path]:
    return vs.run_all(variants, df, jobs=jobs, force=force)


# --- the estimator check: the same seven variables under the structural package's prior ----------------

#: Structural ordering, slow to fast: world prices, activity, labour, inflation, expectations, policy, exchange rate.
def ordering(target: str) -> tuple[str, ...]:
    return ("BCPI", "OUTPUT_GAP", "UNEMP", target, "INFEXP_CONSENSUS", "POLICY_RATE", "USDCAD")


def estimator_cells(cfg: Config) -> list[vs.Variant]:
    """The seven-variable model estimated by bsvars (structural prior). Its BVAR twin is round 1's
    ``add_INFEXP_CONSENSUS`` on the same group-A sample, so the two differ only in the prior."""
    return [vs.Variant("bsvars_seven", ordering(cfg.target), "estimator", "the seven variables under the bsvars prior",
                       target=cfg.target, out=cfg.out("estimator"), horizons=HORIZONS)]


def bsvars_spec(v: vs.Variant) -> ModelSpec:
    stationary = [s for s in v.variables if s in vs.STATIONARY]
    return ModelSpec(model_id=f"sbvar_{v.id}", model_type=ModelType.SBVAR,
                     variables=(v.target, *[s for s in v.variables if s != v.target]), lags=vs.LAGS, ordering=v.variables,
                     fit=bsvars.make_fit(vs.LAGS, ordering=v.variables, stationary=stationary, horizon=max(v.horizons),
                                         draws=vs.DRAWS, burn=vs.BURN))


def run_estimator_check(cfg: Config, df: pd.DataFrame, jobs: int = 1) -> pd.DataFrame:
    """Rows: the seven variables under the BVAR prior (from round 1) and under the bsvars prior."""
    cells = estimator_cells(cfg)
    vs.run_all(cells, df, jobs=jobs, spec_fn=bsvars_spec)
    twin = next(v for v in round1(cfg, "A") if v.id == "add_INFEXP_CONSENSUS")
    rows = [dict(vs.score(twin), prior="BVAR (Minnesota, reduced form)"), dict(vs.score(cells[0]), prior="bsvars (structural)")]
    return pd.DataFrame(rows).set_index("prior")
