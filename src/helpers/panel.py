"""Build the quarterly panel the backtester expects from named series.

Every series the model might use is registered once in :data:`SERIES` under
the column name the model code uses, with how it collapses to quarters and
the transform that puts it in model units. ``build_panel`` fetches, aligns
and trims.

    from helpers import panel
    df = panel.build_panel(["CPI_TRIM", "BCPI", "OUTPUT_GAP", "UNEMP", "POLICY_RATE", "USDCAD"])
    panel.describe()          # table of every registered series

Conventions
-----------
- Quarters are stamped at the quarter start (``QS``), like the smoke-test
  notebooks. Monthly and daily series are averaged within the quarter;
  series that are already quarterly are taken as is.
- ``log100`` is 100*ln(x), so a one-unit move is about one percent; ``yoy``
  is the percent change over four quarters; ``saar`` the annualised
  quarter-on-quarter percent change. Valet's CPI series are already y/y
  rates and stay as levels (see ``references/data_sources.md``).
- A partial current quarter (monthly data not yet covering all three months)
  is dropped, so a two-month average never poses as a full quarter.

Splices
-------
- ``POLICY_RATE``: Valet ``V39079`` starts in 2009. Since February 1996 the
  Bank rate has been the top of the operating band, 25 bp above the target,
  so the StatCan Bank rate (``v122530``) minus 0.25 extends the target back
  to 1996Q2. Monthly averages agree with the published target to within
  rounding except in rate-change months.
- ``USDCAD``: StatCan ``v37426`` (monthly average, to April 2017) then Valet
  ``FXMUSDCAD`` (monthly average, from January 2017); they agree in the overlap.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Iterable

import numpy as np
import pandas as pd

from . import data


@dataclass(frozen=True)
class SeriesDef:
    name: str
    label: str
    source: str
    fetch: Callable[[], pd.Series]
    transform: str = "level"  # level | log100 | yoy | saar
    agg: str = "mean"  # mean | last
    units: str = ""
    notes: str = ""


def _valet(series_id: str) -> Callable[[], pd.Series]:
    return lambda: data.valet(series_id).iloc[:, 0].astype(float).dropna()


def _statcan(vector: str) -> Callable[[], pd.Series]:
    return lambda: data.statcan_vector(vector, n=2000).iloc[:, 0].astype(float).dropna()


def _fred(series_id: str) -> Callable[[], pd.Series]:
    def _fetch() -> pd.Series:
        from . import targets
        return targets.fred(series_id).astype(float).dropna()
    return _fetch


def _data(fn: str) -> Callable[[], pd.Series]:
    def _fetch() -> pd.Series:
        return getattr(data, fn)().astype(float).dropna()
    return _fetch


def _policy_rate_spliced() -> pd.Series:
    target = data.valet("V39079").iloc[:, 0].astype(float).dropna().resample("MS").mean().dropna()
    bank_rate = data.statcan_vector("v122530", n=2000).iloc[:, 0].astype(float).dropna()
    return target.combine_first((bank_rate - 0.25).loc["1996-04-01":]).sort_index()


def _usdcad_spliced() -> pd.Series:
    old = data.statcan_vector("v37426", n=2000).iloc[:, 0].astype(float).dropna()
    new = data.valet("FXMUSDCAD").iloc[:, 0].astype(float).dropna()
    return pd.concat([old.loc[: new.index.min() - pd.Timedelta(days=1)], new]).sort_index()


SERIES: dict[str, SeriesDef] = {
    s.name: s
    for s in [
        # commodity prices
        SeriesDef("BCPI", "Bank of Canada commodity price index, total", "Valet M.BCPI", _valet("M.BCPI"),
                  "log100", units="100*ln(index)", notes="Monthly, 1972 onward, USD terms."),
        SeriesDef("BCPI_ENERGY", "BCPI energy sub-index", "Valet M.ENER", _valet("M.ENER"),
                  "log100", units="100*ln(index)", notes="The oil-price option; crude dominates the weights."),
        # inflation
        SeriesDef("CPI_TRIM", "CPI-trim, y/y %", "Valet CPI_TRIM", _valet("CPI_TRIM"),
                  units="percent", notes="Already a y/y rate. The Bank's preferred core measure."),
        SeriesDef("CPI_TOTAL", "Total CPI inflation, y/y %", "Valet STATIC_TOTALCPICHANGE", _valet("STATIC_TOTALCPICHANGE"),
                  units="percent", notes="Already a y/y rate. For oil-price risk scenarios."),
        # labour
        SeriesDef("UNEMP", "Unemployment rate, SA, %", "StatCan v2062815", _statcan("v2062815"),
                  units="percent", notes="Monthly, 1976 onward."),
        # policy rate / yields
        SeriesDef("POLICY_RATE", "Target for the overnight rate, %", "Valet V39079 + StatCan v122530 - 0.25 before 2009",
                  _policy_rate_spliced, units="percent", notes="1996Q2 onward; see module docstring."),
        SeriesDef("GOC_2Y", "GoC 2-year benchmark yield, %", "Valet BD.CDN.2YR.DQ.YLD", _valet("BD.CDN.2YR.DQ.YLD"),
                  units="percent", notes="Daily, 2001 onward."),
        SeriesDef("GOC_10Y", "GoC 10-year benchmark yield, %", "Valet BD.CDN.10YR.DQ.YLD", _valet("BD.CDN.10YR.DQ.YLD"),
                  units="percent", notes="Daily, 2001 onward."),
        # activity
        SeriesDef("OUTPUT_GAP", "Output gap, current MPR estimate, % of potential", "Valet INDINF_OUTGAPMPR_Q",
                  _valet("INDINF_OUTGAPMPR_Q"), agg="last", units="percent",
                  notes="Quarterly, 1981 onward. Latest vintage, so heavily revised."),
        SeriesDef("GDP_GROWTH", "Real GDP growth, q/q annualised %", "StatCan v62305752", _statcan("v62305752"),
                  "saar", agg="last", units="percent", notes="Quarterly chained-dollar GDP, 1961 onward."),
        SeriesDef("GDP_MONTHLY", "Monthly real GDP by industry, 100*ln", "StatCan v65201210", _statcan("v65201210"),
                  "log100", units="100*ln(chained 2017 CAD)", notes="Monthly from 1997, averaged within the quarter; the "
                  "activity measure that updates fastest (about two months after the reference month)."),
        # exchange rate
        SeriesDef("USDCAD", "USD/CAD, monthly average", "StatCan v37426 + Valet FXMUSDCAD from 2017", _usdcad_spliced,
                  "log100", units="100*ln(CAD per USD)", notes="Up = CAD weaker. 1950 onward."),
        SeriesDef("CEER", "Nominal Canadian effective exchange rate", "Valet CEER_BROADNM", _valet("CEER_BROADNM"),
                  "log100", units="100*ln(index)", notes="Up = CAD stronger (opposite sign to USDCAD). 1999 onward."),
        # candidates from the 2026-10-03 screen (tests/eda/candidates.csv), for the variable search
        SeriesDef("OUTPUT_GAP_INTEGRATED", "Output gap, integrated framework, % of potential", "Valet INDINF_OUTGAPI_Q",
                  _valet("INDINF_OUTGAPI_Q"), agg="last", units="percent", notes="Quarterly, 1981 onward. Latest vintage."),
        SeriesDef("OUTPUT_GAP_EMF", "Output gap, extended multivariate filter, % of potential", "Valet INDINF_OUTGAPM_Q",
                  _valet("INDINF_OUTGAPM_Q"), agg="last", units="percent", notes="Quarterly, 1981 onward. Latest vintage."),
        SeriesDef("NHPI", "New housing price index, y/y %", "StatCan v111955442", _statcan("v111955442"),
                  "yoy", units="percent", notes="Monthly index averaged within the quarter, then y/y. 1981 onward."),
        SeriesDef("EI_BENEFICIARIES", "EI regular beneficiaries, y/y %", "StatCan v64549350", _statcan("v64549350"),
                  "yoy", units="percent", notes="Monthly SA count averaged within the quarter, then y/y. 1997 onward."),
        SeriesDef("INFEXP_CONSENSUS", "Consensus CPI forecast 2-3 years ahead, %", "Valet INDINF_EXPECTTWOTHREE_Q",
                  _valet("INDINF_EXPECTTWOTHREE_Q"), agg="last", units="percent", notes="Quarterly, 1993 onward."),
        SeriesDef("INFEXP_BOND", "Bond-implied inflation expectations, %", "Valet INDINF_INFEXP_BOND_Q",
                  _valet("INDINF_INFEXP_BOND_Q"), agg="last", units="percent", notes="Quarterly, 1991Q4 onward."),
        SeriesDef("FAM_IO", "Foreign activity measure (FAM-IO)", "Valet INDINF_FAM_WIOD_Q", _valet("INDINF_FAM_WIOD_Q"),
                  "log100", agg="last", units="100*ln(index)", notes="Foreign demand for non-commodity exports, 2007=100, 1992 onward."),
        SeriesDef("US_GDP", "US real GDP", "FRED GDPC1", _fred("GDPC1"),
                  "log100", agg="last", units="100*ln(chained 2017 USD)", notes="Quarterly SAAR level; needs FRED_API_KEY."),
        SeriesDef("LABOUR_FORCE", "Labour force, SA", "StatCan v2062810", _statcan("v2062810"),
                  "log100", units="100*ln(thousands)", notes="Monthly averaged within the quarter. 1976 onward."),
        SeriesDef("EMP_MANUF", "Manufacturing employment, SA", "StatCan v2057609", _statcan("v2057609"),
                  "log100", units="100*ln(thousands)", notes="Monthly averaged within the quarter. 1976 onward."),
        # the rest of the screened tracker, for the everything-as-add-one round
        SeriesDef("GSCPI", "Global Supply Chain Pressure Index, s.d. from mean", "NY Fed (helpers.data.gscpi)", _data("gscpi"),
                  units="standard deviations", notes="Monthly averaged within the quarter, 1998 onward. Zero-mean series: level, stationary."),
        SeriesDef("BRENT", "Brent crude, USD/bbl", "EIA (helpers.data.brent)", _data("brent"),
                  "log100", units="100*ln(USD/bbl)", notes="Monthly averaged within the quarter, 1987 onward."),
        SeriesDef("GRACE", "Global real activity for Canadian exports (GRACE)", "Valet INDINF_GRACE_Q", _valet("INDINF_GRACE_Q"),
                  "log100", agg="last", units="100*ln(index)", notes="2007=100, quarterly from 1992."),
        SeriesDef("WAGE_SEPH", "SEPH average weekly earnings, y/y %", "Valet INDINF_SEPHWC_M", _valet("INDINF_SEPHWC_M"),
                  units="percent", notes="Already y/y; monthly averaged within the quarter, 1998 onward."),
        SeriesDef("WAGE_LFS_MICRO", "LFS-Micro wage growth, y/y %", "Valet INDINF_LFSMICRO_M", _valet("INDINF_LFSMICRO_M"),
                  units="percent", notes="Already y/y; monthly averaged within the quarter, 1998 onward."),
        SeriesDef("WAGE_LFS", "LFS average hourly wage, y/y %", "StatCan v2132579", _statcan("v2132579"),
                  "yoy", units="percent", notes="NSA level averaged within the quarter, then y/y. 1997 onward."),
        SeriesDef("ULC_BUSINESS", "Unit labour cost, business sector, y/y %", "StatCan v1409159", _statcan("v1409159"),
                  "yoy", agg="last", units="percent", notes="Quarterly SA index, then y/y. 1981 onward."),
        SeriesDef("ULC_TOTAL", "Unit labour cost, total economy, y/y %", "Valet INDINF_ULCTE_Q", _valet("INDINF_ULCTE_Q"),
                  agg="last", units="percent", notes="Already y/y, quarterly from 1981."),
        SeriesDef("IPPI", "Industrial product price index, y/y %", "StatCan v1230995983", _statcan("v1230995983"),
                  "yoy", units="percent", notes="Monthly index averaged within the quarter, then y/y. 1956 onward."),
        SeriesDef("POPULATION", "Population, y/y %", "StatCan v1", _statcan("v1"),
                  "yoy", agg="last", units="percent", notes="Quarterly estimate, then y/y. 1946 onward."),
        SeriesDef("LT_UNEMP_SHARE", "Share unemployed 27 weeks or more, %", "StatCan v1078668606", _statcan("v1078668606"),
                  units="percent", notes="SA, monthly averaged within the quarter. 1976 onward."),
        SeriesDef("UNEMP_ON", "Unemployment rate, Ontario, SA, %", "StatCan v2063949", _statcan("v2063949"),
                  units="percent", notes="Monthly averaged within the quarter. 1976 onward."),
        SeriesDef("UNEMP_QC", "Unemployment rate, Quebec, SA, %", "StatCan v2063760", _statcan("v2063760"),
                  units="percent", notes="Monthly averaged within the quarter. 1976 onward."),
        SeriesDef("EMP_RATE_PRIME", "Employment rate, 25-54, SA, %", "StatCan v2062952", _statcan("v2062952"),
                  units="percent", notes="Monthly averaged within the quarter. 1976 onward."),
        SeriesDef("PARTICIPATION", "Participation rate, SA, %", "StatCan v2062816", _statcan("v2062816"),
                  units="percent", notes="Monthly averaged within the quarter. 1976 onward."),
        SeriesDef("BOS_LABOUR_SHORTAGE", "BOS labour shortages, % of firms", "Valet INDINF_SLSALLSEC_Q", _valet("INDINF_SLSALLSEC_Q"),
                  agg="last", units="percent", notes="Quarterly from 1997Q3."),
        SeriesDef("BOS_LABOUR_SHORTAGE_INTENSITY", "BOS intensity of labour shortages, balance", "Valet INDINF_BOS_LSI_Q",
                  _valet("INDINF_BOS_LSI_Q"), agg="last", units="balance of opinion", notes="Quarterly from 2001."),
        SeriesDef("GOC_5Y", "GoC 5-year benchmark yield, %", "Valet BD.CDN.5YR.DQ.YLD", _valet("BD.CDN.5YR.DQ.YLD"),
                  units="percent", notes="Daily, 2001 onward."),
        SeriesDef("GOC_LONG", "GoC long-term benchmark yield, %", "Valet BD.CDN.LONG.DQ.YLD", _valet("BD.CDN.LONG.DQ.YLD"),
                  units="percent", notes="Daily, 2001 onward."),
        SeriesDef("MKT_1Y3Y", "Marketable bond average yield 1-3y, %", "Valet CDN.AVG.1YTO3Y.AVG", _valet("CDN.AVG.1YTO3Y.AVG"),
                  units="percent", notes="Daily, 2001 onward."),
        SeriesDef("MKT_10Y_PLUS", "Marketable bond average yield over 10y, %", "Valet CDN.AVG.OVER.10.AVG", _valet("CDN.AVG.OVER.10.AVG"),
                  units="percent", notes="Daily, 2001 onward."),
    ]
}


def apply_transform(s: pd.Series, kind: str) -> pd.Series:
    if kind == "level":
        return s
    if kind == "log100":
        return 100.0 * np.log(s)
    if kind == "yoy":
        return 100.0 * (s / s.shift(4) - 1.0)
    if kind == "saar":
        return 100.0 * ((s / s.shift(1)) ** 4 - 1.0)
    raise ValueError(f"unknown transform {kind!r}")


def fetch_quarterly(name: str) -> pd.Series:
    """One registered series as a transformed quarterly column."""
    sd = SERIES[name]
    raw = sd.fetch().dropna().sort_index()
    q = raw.resample("QS").mean() if sd.agg == "mean" else raw.resample("QS").last()
    q = apply_transform(q.dropna(), sd.transform).dropna()
    if sd.agg == "mean" and not q.empty:
        # Drop the current quarter if the raw data has not reached its last month.
        raw_end = raw.index.max().to_period("M").to_timestamp()
        if raw_end < q.index.max() + pd.DateOffset(months=2):
            q = q.iloc[:-1]
    q.name = name
    return q


def build_panel(
    names: Iterable[str],
    start: str | None = None,
    end: str | None = None,
    *,
    cache: dict[str, pd.Series] | None = None,
) -> pd.DataFrame:
    """Quarterly DataFrame with one column per requested series, trimmed to
    the window where every column is available. ``cache`` (name -> series)
    lets a notebook fetch each series once across several panels."""
    names = list(names)
    unknown = [n for n in names if n not in SERIES]
    if unknown:
        raise KeyError(f"unknown series {unknown}; registered: {sorted(SERIES)}")
    cols = {}
    for n in names:
        if cache is None or n not in cache:
            s = fetch_quarterly(n)
            if cache is not None:
                cache[n] = s
        cols[n] = s if cache is None else cache[n]
    df = pd.DataFrame(cols).sort_index()
    if start is not None:
        df = df.loc[df.index >= pd.Timestamp(start)]
    if end is not None:
        df = df.loc[df.index <= pd.Timestamp(end)]
    return df.dropna()


def describe() -> pd.DataFrame:
    """Table of registered series: label, source, transform, units, notes."""
    rows = [
        {"name": s.name, "label": s.label, "source": s.source, "transform": s.transform, "agg": s.agg, "units": s.units, "notes": s.notes}
        for s in SERIES.values()
    ]
    return pd.DataFrame(rows).set_index("name")
