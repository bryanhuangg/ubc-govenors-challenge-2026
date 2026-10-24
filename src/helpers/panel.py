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
  quarter-on-quarter percent change and ``qoq`` the same change not
  annualised. Valet's CPI series are already y/y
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
    transform: str = "level"  # level | log100 | yoy | saar | qoq
    agg: str = "mean"  # mean | last
    units: str = ""
    notes: str = ""


def _valet(series_id: str) -> Callable[[], pd.Series]:
    return lambda: data.valet(series_id).iloc[:, 0].astype(float).dropna()


def _statcan(vector: str) -> Callable[[], pd.Series]:
    return lambda: data.statcan_vector(vector, n=2000).iloc[:, 0].astype(float).dropna()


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
        SeriesDef("BCPI_GROWTH", "BCPI growth, q/q annualised %", "Valet M.BCPI", _valet("M.BCPI"),
                  "saar", units="percent", notes="The same index as BCPI, as a growth rate of its quarterly average."),
        SeriesDef("BCPI_ENERGY", "BCPI energy sub-index", "Valet M.ENER", _valet("M.ENER"),
                  "log100", units="100*ln(index)", notes="The oil-price option; crude dominates the weights."),
        SeriesDef("BRENT", "Brent crude oil price, USD per barrel", "EIA RBRTEm (data/raw/brent_monthly.csv)",
                  lambda: data.brent().astype(float).dropna(), units="USD per barrel",
                  notes="Monthly average, 1987 onward. In levels, as the exogenous variable in oil-price scenarios."),
        SeriesDef("BRENT_GROWTH", "Brent crude oil price growth, q/q %", "EIA RBRTEm (data/raw/brent_monthly.csv)",
                  lambda: data.brent().astype(float).dropna(), "qoq", units="percent",
                  notes="The same price as BRENT, as the growth rate of its quarterly average, not annualised."),
        # retail fuel prices
        SeriesDef("GASOLINE", "Regular gasoline pump price, cents per litre", "StatCan 18-10-0001-01, mean of 13 cities",
                  lambda: data.pump_price("gasoline"), units="cents per litre",
                  notes="Self-service, monthly average, 1990 onward; see helpers.data.pump_price."),
        SeriesDef("GASOLINE_GROWTH", "Regular gasoline pump price growth, q/q %", "StatCan 18-10-0001-01, mean of 13 cities",
                  lambda: data.pump_price("gasoline"), "qoq", units="percent",
                  notes="The same price as GASOLINE, as the growth rate of its quarterly average, not annualised."),
        SeriesDef("DIESEL", "Diesel pump price, cents per litre", "StatCan 18-10-0001-01, mean of 13 cities",
                  lambda: data.pump_price("diesel"), units="cents per litre",
                  notes="Self-service, monthly average, 1990 onward; see helpers.data.pump_price."),
        SeriesDef("DIESEL_GROWTH", "Diesel pump price growth, q/q %", "StatCan 18-10-0001-01, mean of 13 cities",
                  lambda: data.pump_price("diesel"), "qoq", units="percent",
                  notes="The same price as DIESEL, as the growth rate of its quarterly average, not annualised."),
        # inflation
        SeriesDef("CPI_TRIM", "CPI-trim, y/y %", "Valet CPI_TRIM", _valet("CPI_TRIM"),
                  units="percent", notes="Already a y/y rate. The Bank's preferred core measure."),
        SeriesDef("CPI_TOTAL", "Total CPI inflation, y/y %", "Valet STATIC_TOTALCPICHANGE", _valet("STATIC_TOTALCPICHANGE"),
                  units="percent", notes="Already a y/y rate. For oil-price risk scenarios."),
        # inflation expectations
        SeriesDef("INFEXP_CONSENSUS", "Consensus CPI inflation forecast, 2 to 3 years ahead, %", "Valet INDINF_EXPECTTWOTHREE_Q",
                  _valet("INDINF_EXPECTTWOTHREE_Q"), agg="last", units="percent",
                  notes="Quarterly, 1993 onward. Rounded to 0.1 and almost flat at 2.0."),
        SeriesDef("INFEXP_BOND", "Inflation expectations implicit in the nominal-RRB bond spread, %", "Valet INDINF_INFEXP_BOND_Q",
                  _valet("INDINF_INFEXP_BOND_Q"), agg="last", units="percent",
                  notes="Quarterly, 1991Q4 onward. Moves far more than the consensus (1.0 to 4.6)."),
        # labour
        SeriesDef("UNEMP", "Unemployment rate, SA, %", "StatCan v2062815", _statcan("v2062815"),
                  units="percent", notes="Monthly, 1976 onward."),
        # policy rate / yields
        SeriesDef("POLICY_RATE", "Target for the overnight rate, %", "Valet V39079 + StatCan v122530 - 0.25 before 2009",
                  _policy_rate_spliced, units="percent", notes="1996Q2 onward; see module docstring."),
        SeriesDef("US_POLICY_RATE", "US federal funds target rate, %", "FRED DFEDTAR, then midpoint of DFEDTARL/DFEDTARU from Dec 2008",
                  data.us_policy_rate, units="percent",
                  notes="1982M9 onward, cached data/raw/us_policy_rate.csv. Delete the cache to refresh."),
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
        # exchange rate
        SeriesDef("USDCAD", "USD/CAD, monthly average", "StatCan v37426 + Valet FXMUSDCAD from 2017", _usdcad_spliced,
                  "log100", units="100*ln(CAD per USD)", notes="Up = CAD weaker. 1950 onward."),
        SeriesDef("CEER", "Nominal Canadian effective exchange rate", "Valet CEER_BROADNM", _valet("CEER_BROADNM"),
                  "log100", units="100*ln(index)", notes="Up = CAD stronger (opposite sign to USDCAD). 1999 onward."),
        # trade
        SeriesDef("TPU", "Trade policy uncertainty (Caldara et al.)", "matteoiacoviello.com, cached data/raw/tpu_monthly.csv",
                  data.tpu, "log100", units="100*ln(index)",
                  notes="Monthly, 1960 onward. US news-based; spikes in 2018-19 and 2025. Delete the cache to refresh."),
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
    if kind == "qoq":
        return 100.0 * (s / s.shift(1) - 1.0)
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
