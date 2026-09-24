"""Build the quarterly panel the backtester expects from named series.

The backtesting framework wants "an analysis-ready quarterly panel": a
DataFrame with a quarterly DatetimeIndex and one column per variable. This
module owns the step between the raw fetchers in ``helpers.data`` and that
panel. Every series the team has considered for the model is registered once
in :data:`SERIES` under the column name the model code uses, together with
how it is aggregated to quarters and which transform puts it in model units.

Usage
-----
    from helpers import panel
    df = panel.build_panel(["CPI_TRIM", "UNEMP", "POLICY_RATE", "OUTPUT_GAP",
                            "BCPI", "USDCAD"], start="1995-01-01")
    panel.describe()          # table of every registered series

Conventions
-----------
- Quarters are stamped at the quarter start (``QS``), matching the smoke-test
  notebooks and the EDA engine's ``align_frequency``.
- Monthly and daily series are averaged within the quarter (``agg="mean"``);
  series that are already quarterly are taken as is.
- Transforms are applied *after* aggregation. ``log100`` is 100*ln(x), so a
  one-unit move is roughly one percent; ``yoy`` is the percent change over
  four quarters; ``saar`` is the annualised quarter-on-quarter percent change.
- Rates that Valet already publishes as year-over-year percent changes
  (``CPI_TRIM``, ``STATIC_TOTALCPICHANGE``) are kept as levels. See
  ``references/data_sources.md`` for the gotcha.

Splices
-------
Two columns are stitched from a retired and a current series because no
single source covers the full history:

- ``POLICY_RATE``: Valet ``V39079`` (daily target for the overnight rate)
  starts in 2009. Since 22 February 1996 the Bank rate has been the top of the
  operating band, 25 bp above the target, so the StatCan Bank rate
  (``v122530``, monthly) minus 0.25 extends the target back to 1996Q2. The
  two agree to within rounding over 2009-2026 (checked in
  ``notebooks/sbvar_prototype.ipynb``).
- ``USDCAD``: StatCan ``v37426`` (monthly average noon rate, to April 2017)
  followed by Valet ``FXMUSDCAD`` (monthly average, from January 2017). Both
  are monthly averages of the same rate and agree in the overlap.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Iterable

import numpy as np
import pandas as pd

from . import data

# ---------------------------------------------------------------------------
# Registry
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class SeriesDef:
    """One registered series and how it becomes a panel column."""

    name: str
    label: str
    source: str
    fetch: Callable[[], pd.Series]
    transform: str = "level"  # level | log100 | yoy | saar | diff
    agg: str = "mean"  # mean | last  (how sub-quarterly data collapses to quarters)
    units: str = ""
    slot: str = ""  # which of the six model slots this is an option for
    notes: str = ""
    tags: tuple[str, ...] = field(default_factory=tuple)


def _valet(series_id: str) -> Callable[[], pd.Series]:
    def _fetch() -> pd.Series:
        s = data.valet(series_id).iloc[:, 0].astype(float).dropna()
        s.name = series_id
        return s

    return _fetch


def _statcan(vector: str) -> Callable[[], pd.Series]:
    def _fetch() -> pd.Series:
        df = data.statcan_vector(vector, n=2000)
        col = f"v{str(vector).lower().lstrip('v')}"
        s = df[col].astype(float).dropna()
        s.name = col
        return s

    return _fetch


def _policy_rate_spliced() -> pd.Series:
    """Target for the overnight rate, monthly, 1996Q2 onward (see module docstring)."""
    target = data.valet("V39079").iloc[:, 0].astype(float).dropna()
    bank_rate = data.statcan_vector("v122530", n=2000).iloc[:, 0].astype(float).dropna()
    implied = (bank_rate - 0.25).loc["1996-04-01":]
    # Monthly-average the daily target so the two pieces share a frequency,
    # then let the published target win wherever it exists.
    target_m = target.resample("MS").mean().dropna()
    out = target_m.combine_first(implied).sort_index()
    out.name = "POLICY_RATE"
    return out


def _usdcad_spliced() -> pd.Series:
    """USD/CAD monthly average, 1950 onward (see module docstring)."""
    old = data.statcan_vector("v37426", n=2000).iloc[:, 0].astype(float).dropna()
    new = data.valet("FXMUSDCAD").iloc[:, 0].astype(float).dropna()
    out = pd.concat([old.loc[: new.index.min() - pd.Timedelta(days=1)], new]).sort_index()
    out.name = "USDCAD"
    return out


SERIES: dict[str, SeriesDef] = {}


def _register(sd: SeriesDef) -> SeriesDef:
    SERIES[sd.name] = sd
    return sd


# --- slot 1: commodity prices -------------------------------------------------
_register(SeriesDef(
    name="BCPI", label="Bank of Canada commodity price index, total", source="Valet M.BCPI",
    fetch=_valet("M.BCPI"), transform="log100", units="100*ln(index)", slot="commodity",
    notes="Monthly, 1972 onward. USD terms.", tags=("external", "commodity"),
))
_register(SeriesDef(
    name="BCPI_ENERGY", label="BCPI energy sub-index (oil, gas, coal)", source="Valet M.ENER",
    fetch=_valet("M.ENER"), transform="log100", units="100*ln(index)", slot="commodity",
    notes="The oil-price option. Crude oil dominates the weights; no FRED key needed unlike WTI.",
    tags=("external", "commodity", "oil"),
))

# --- slot 2: inflation --------------------------------------------------------
_register(SeriesDef(
    name="CPI_TRIM", label="CPI-trim, y/y %", source="Valet CPI_TRIM",
    fetch=_valet("CPI_TRIM"), transform="level", units="percent", slot="inflation",
    notes="Already a y/y rate. The Bank's preferred core measure; baseline choice.",
    tags=("inflation", "core"),
))
_register(SeriesDef(
    name="CPI_MEDIAN", label="CPI-median, y/y %", source="Valet CPI_MEDIAN",
    fetch=_valet("CPI_MEDIAN"), transform="level", units="percent", slot="inflation",
    notes="Already a y/y rate.", tags=("inflation", "core"),
))
_register(SeriesDef(
    name="CPI_XFE", label="CPI excluding food and energy, y/y %", source="StatCan v41691233",
    fetch=_statcan("v41691233"), transform="yoy", units="percent", slot="inflation",
    notes="Index, so y/y is computed here. 1961 onward.", tags=("inflation", "core"),
))
_register(SeriesDef(
    name="CPI_TOTAL", label="Total CPI inflation, y/y %", source="Valet STATIC_TOTALCPICHANGE",
    fetch=_valet("STATIC_TOTALCPICHANGE"), transform="level", units="percent", slot="inflation",
    notes="Already a y/y rate. Use for risk scenarios where energy prices matter.",
    tags=("inflation", "headline"),
))

# --- slot 3: labour -----------------------------------------------------------
_register(SeriesDef(
    name="UNEMP", label="Unemployment rate, SA, %", source="StatCan v2062815",
    fetch=_statcan("v2062815"), transform="level", units="percent", slot="labour",
    notes="Monthly, 1976 onward.", tags=("labour", "slack"),
))

# --- slot 4: policy rate / yields ---------------------------------------------
_register(SeriesDef(
    name="POLICY_RATE", label="Target for the overnight rate, %",
    source="Valet V39079 spliced with StatCan v122530 - 0.25 before 2009",
    fetch=_policy_rate_spliced, transform="level", units="percent", slot="rate",
    notes="1996Q2 onward. See module docstring for the splice.", tags=("policy",),
))
_register(SeriesDef(
    name="GOC_2Y", label="Government of Canada 2-year benchmark yield, %",
    source="Valet BD.CDN.2YR.DQ.YLD", fetch=_valet("BD.CDN.2YR.DQ.YLD"),
    transform="level", units="percent", slot="rate", notes="Daily, 2001 onward.",
    tags=("financial", "yield"),
))
_register(SeriesDef(
    name="GOC_5Y", label="Government of Canada 5-year benchmark yield, %",
    source="Valet BD.CDN.5YR.DQ.YLD", fetch=_valet("BD.CDN.5YR.DQ.YLD"),
    transform="level", units="percent", slot="rate", notes="Daily, 2001 onward.",
    tags=("financial", "yield"),
))
_register(SeriesDef(
    name="GOC_10Y", label="Government of Canada 10-year benchmark yield, %",
    source="Valet BD.CDN.10YR.DQ.YLD", fetch=_valet("BD.CDN.10YR.DQ.YLD"),
    transform="level", units="percent", slot="rate", notes="Daily, 2001 onward.",
    tags=("financial", "yield"),
))

# --- slot 5: activity ---------------------------------------------------------
_register(SeriesDef(
    name="OUTPUT_GAP", label="Output gap, current MPR estimate, % of potential",
    source="Valet INDINF_OUTGAPMPR_Q", fetch=_valet("INDINF_OUTGAPMPR_Q"),
    transform="level", agg="last", units="percent", slot="activity",
    notes="Quarterly, 1981 onward. Latest-vintage Bank estimate, so heavily revised; "
    "INDINF_OUTGAPI_Q / INDINF_OUTGAPM_Q are the two underlying methods.",
    tags=("activity", "slack"),
))
_register(SeriesDef(
    name="GDP_GROWTH", label="Real GDP growth, q/q annualised %", source="StatCan v62305752",
    fetch=_statcan("v62305752"), transform="saar", agg="last", units="percent", slot="activity",
    notes="Quarterly chained-dollar GDP, 1961 onward.", tags=("activity",),
))
_register(SeriesDef(
    name="GDP_YOY", label="Real GDP growth, y/y %", source="StatCan v62305752",
    fetch=_statcan("v62305752"), transform="yoy", agg="last", units="percent", slot="activity",
    notes="Smoother alternative to GDP_GROWTH.", tags=("activity",),
))

# --- slot 6: exchange rate ----------------------------------------------------
_register(SeriesDef(
    name="USDCAD", label="USD/CAD, monthly average",
    source="StatCan v37426 spliced with Valet FXMUSDCAD from 2017",
    fetch=_usdcad_spliced, transform="log100", units="100*ln(CAD per USD)", slot="fx",
    notes="Up = CAD depreciation. 1950 onward.", tags=("financial", "fx"),
))
_register(SeriesDef(
    name="CEER", label="Nominal Canadian effective exchange rate", source="Valet CEER_BROADNM",
    fetch=_valet("CEER_BROADNM"), transform="log100", units="100*ln(index)", slot="fx",
    notes="Up = CAD appreciation (opposite sign to USDCAD). Monthly, 1999 onward.",
    tags=("financial", "fx"),
))
_register(SeriesDef(
    name="CEER_REAL", label="Real Canadian effective exchange rate", source="Valet CEER_BROADM",
    fetch=_valet("CEER_BROADM"), transform="log100", units="100*ln(index)", slot="fx",
    notes="Up = CAD appreciation. Monthly, 1999 onward, published with a two-month lag.",
    tags=("financial", "fx"),
))


# ---------------------------------------------------------------------------
# Building
# ---------------------------------------------------------------------------


def to_quarterly(s: pd.Series, agg: str = "mean") -> pd.Series:
    """Collapse a series of any frequency to quarter-start stamps."""
    s = s.dropna().sort_index()
    if agg == "mean":
        q = s.resample("QS").mean()
    elif agg == "last":
        q = s.resample("QS").last()
    else:
        raise ValueError(f"unknown agg {agg!r}; use 'mean' or 'last'")
    return q.dropna()


def apply_transform(s: pd.Series, kind: str) -> pd.Series:
    """Put a quarterly series in model units. See the module docstring."""
    if kind == "level":
        return s
    if kind == "log100":
        return 100.0 * np.log(s)
    if kind == "yoy":
        return 100.0 * (s / s.shift(4) - 1.0)
    if kind == "saar":
        return 100.0 * ((s / s.shift(1)) ** 4 - 1.0)
    if kind == "diff":
        return s.diff()
    raise ValueError(f"unknown transform {kind!r}")


def fetch_quarterly(name: str) -> pd.Series:
    """Fetch one registered series and return it as a transformed quarterly column.

    The month the raw data reaches is kept in ``series.attrs["raw_end"]`` so
    :func:`build_panel` can tell a complete quarter from a partial one.
    """
    sd = SERIES[name]
    raw = sd.fetch().dropna()
    q = apply_transform(to_quarterly(raw, sd.agg), sd.transform).dropna()
    q.name = name
    q.attrs["raw_end"] = raw.index.max().to_period("M").to_timestamp()
    return q


def build_panel(
    names: Iterable[str],
    start: str | None = None,
    end: str | None = None,
    *,
    drop_incomplete_last: bool = True,
    cache: dict[str, pd.Series] | None = None,
) -> pd.DataFrame:
    """Return a quarterly DataFrame with one column per requested series name.

    Rows are trimmed to the window where every column is non-null, which is
    what the backtester does anyway; doing it here means the printed shape is
    the sample the model will actually see.

    ``drop_incomplete_last`` removes the current quarter from any monthly or
    daily input that has not yet covered all three months of it, so a partial
    quarter average never poses as a full one.

    ``cache`` is an optional dict shared across calls (name -> quarterly
    series) so a notebook testing many variable combinations fetches each
    series once.
    """
    names = list(names)
    unknown = [n for n in names if n not in SERIES]
    if unknown:
        raise KeyError(f"unknown series {unknown}; registered: {sorted(SERIES)}")

    cols = {}
    for n in names:
        if cache is not None and n in cache:
            cols[n] = cache[n]
            continue
        s = fetch_quarterly(n)
        if drop_incomplete_last and SERIES[n].agg == "mean":
            s = _drop_partial_quarter(s)
        if cache is not None:
            cache[n] = s
        cols[n] = s

    df = pd.DataFrame(cols).sort_index()
    if start is not None:
        df = df.loc[df.index >= pd.Timestamp(start)]
    if end is not None:
        df = df.loc[df.index <= pd.Timestamp(end)]
    return df.dropna()


def _drop_partial_quarter(q: pd.Series) -> pd.Series:
    """Drop the last quarter if the raw data does not reach its final month."""
    raw_end = q.attrs.get("raw_end")
    if raw_end is None or q.empty:
        return q
    final_month = q.index.max() + pd.DateOffset(months=2)
    return q.iloc[:-1] if raw_end < final_month else q


def describe(slot: str | None = None) -> pd.DataFrame:
    """Table of registered series: name, slot, source, transform, units, notes."""
    rows = [
        {
            "name": sd.name, "slot": sd.slot, "label": sd.label, "source": sd.source,
            "transform": sd.transform, "agg": sd.agg, "units": sd.units, "notes": sd.notes,
        }
        for sd in SERIES.values()
        if slot is None or sd.slot == slot
    ]
    return pd.DataFrame(rows).set_index("name")


def options(slot: str) -> list[str]:
    """Registered series names competing for one model slot."""
    return [sd.name for sd in SERIES.values() if sd.slot == slot]


SLOTS: tuple[str, ...] = ("commodity", "inflation", "labour", "rate", "activity", "fx")
