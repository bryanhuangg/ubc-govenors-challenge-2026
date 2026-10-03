"""Policy targets that candidate variables are judged against.

The Governor's Challenge asks for a three-year projection of GDP growth, CPI
inflation and financial conditions, ending in an overnight rate recommendation.
A candidate variable earns a slot in the model by helping forecast one of those.
This module supplies the series to test against.

All IDs below were verified against the live Valet and StatCan WDS APIs.

FRED-sourced targets require a free API key in the ``FRED_API_KEY`` environment
variable (https://fredaccount.stlouisfed.org/apikeys). They are skipped with a
warning when the key is absent; every Canadian target works without a key.
"""

from __future__ import annotations

import os
from pathlib import Path
from dataclasses import dataclass, field
from typing import Callable

import pandas as pd
import requests

from . import data

FRED = "https://api.stlouisfed.org/fred/series/observations"


@dataclass
class Target:
    """A forecast target, with the transform that puts it in presentation units."""

    key: str
    label: str
    units: str
    source: str
    fetch: Callable[[], pd.Series]
    transform: str = "level"  # applied by the EDA engine
    needs_fred: bool = False
    tags: list[str] = field(default_factory=list)


def _valet_series(series_id: str) -> Callable[[], pd.Series]:
    def _fetch() -> pd.Series:
        df = data.valet(series_id)
        return df[series_id].dropna()

    return _fetch


def _statcan_series(vector: str) -> Callable[[], pd.Series]:
    def _fetch() -> pd.Series:
        df = data.statcan_vector(vector)
        col = f"v{str(vector).lower().lstrip('v')}"
        return df[col].dropna()

    return _fetch


def _fred_series(series_id: str) -> Callable[[], pd.Series]:
    def _fetch() -> pd.Series:
        key = fred_key()
        if not key:
            raise RuntimeError("FRED_API_KEY is not set")
        r = requests.get(
            FRED,
            params={
                "series_id": series_id,
                "api_key": key,
                "file_type": "json",
                "observation_start": "1960-01-01",
            },
            timeout=60,
        )
        r.raise_for_status()
        obs = r.json()["observations"]
        s = pd.Series(
            {pd.Timestamp(o["date"]): _to_float(o["value"]) for o in obs}
        ).dropna()
        s.index = pd.to_datetime(s.index)
        return s.sort_index()

    return _fetch


def fred(series_id: str) -> pd.Series:
    """Fetch one FRED series as a dated Series. Needs ``FRED_API_KEY`` in the environment."""
    return _fred_series(series_id)()


def _to_float(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def fred_key() -> str | None:
    """Return the FRED API key from the environment or a ``.env`` at the repo root, or None."""
    key = os.environ.get("FRED_API_KEY")
    if key:
        return key
    env = Path(__file__).resolve().parents[2] / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            k, _, v = line.partition("=")
            if k.strip() == "FRED_API_KEY" and v.strip():
                return v.strip().strip("'\"")
    return None


# ---------------------------------------------------------------------------
# Registry
# ---------------------------------------------------------------------------

TARGETS: dict[str, Target] = {
    "cpi": Target(
        key="cpi",
        label="Total CPI inflation, y/y %",
        units="percent",
        source="Valet STATIC_TOTALCPICHANGE",
        fetch=_valet_series("STATIC_TOTALCPICHANGE"),
        transform="level",
        tags=["inflation", "headline"],
    ),
    "cpi_trim": Target(
        key="cpi_trim",
        label="CPI-trim, y/y %",
        units="percent",
        source="Valet CPI_TRIM",
        fetch=_valet_series("CPI_TRIM"),
        transform="level",
        tags=["inflation", "core"],
    ),
    "cpi_median": Target(
        key="cpi_median",
        label="CPI-median, y/y %",
        units="percent",
        source="Valet CPI_MEDIAN",
        fetch=_valet_series("CPI_MEDIAN"),
        transform="level",
        tags=["inflation", "core"],
    ),
    "gdp_m": Target(
        key="gdp_m",
        label="Monthly real GDP by industry, y/y %",
        units="percent",
        source="StatCan v65201210 (36-10-0434-01)",
        fetch=_statcan_series("v65201210"),
        transform="yoy",
        tags=["activity"],
    ),
    "gdp_q": Target(
        key="gdp_q",
        label="Quarterly real GDP, q/q SAAR %",
        units="percent",
        source="StatCan v62305752 (36-10-0104-01)",
        fetch=_statcan_series("v62305752"),
        transform="saar",
        tags=["activity"],
    ),
    "unemp": Target(
        key="unemp",
        label="Unemployment rate (SA)",
        units="percent",
        source="StatCan v2062815 (14-10-0287-01)",
        fetch=_statcan_series("v2062815"),
        transform="level",
        tags=["labour", "slack"],
    ),
    "rate": Target(
        key="rate",
        label="Target for the overnight rate",
        units="percent",
        source="Valet V39079",
        fetch=_valet_series("V39079"),
        transform="level",
        tags=["policy"],
    ),
    "us_cpi": Target(
        key="us_cpi",
        label="US CPI, y/y %",
        units="percent",
        source="FRED CPIAUCSL",
        fetch=_fred_series("CPIAUCSL"),
        transform="yoy",
        needs_fred=True,
        tags=["external", "inflation"],
    ),
    "fed_funds": Target(
        key="fed_funds",
        label="Effective federal funds rate",
        units="percent",
        source="FRED FEDFUNDS",
        fetch=_fred_series("FEDFUNDS"),
        transform="level",
        needs_fred=True,
        tags=["external", "policy"],
    ),
    "wti": Target(
        key="wti",
        label="WTI crude, y/y %",
        units="percent",
        source="FRED DCOILWTICO",
        fetch=_fred_series("DCOILWTICO"),
        transform="yoy",
        needs_fred=True,
        tags=["external", "commodity"],
    ),
}

#: Targets used when ``--targets`` is not given. Canadian, no API key required.
DEFAULT_TARGETS = ["cpi", "cpi_trim", "gdp_m", "unemp", "rate"]


def resolve(keys: list[str] | None) -> tuple[list[Target], list[str]]:
    """Return (targets, skipped_messages) for the requested keys.

    ``"all"`` selects the whole registry. FRED targets are dropped with an
    explanatory message when ``FRED_API_KEY`` is unset.
    """
    if not keys:
        keys = list(DEFAULT_TARGETS)
    if len(keys) == 1 and keys[0] == "all":
        keys = list(TARGETS)

    chosen: list[Target] = []
    skipped: list[str] = []
    have_key = fred_key() is not None
    for k in keys:
        t = TARGETS.get(k)
        if t is None:
            skipped.append(f"{k}: unknown target (see --list-targets)")
            continue
        if t.needs_fred and not have_key:
            skipped.append(f"{k}: needs FRED_API_KEY (unset), skipped")
            continue
        chosen.append(t)
    return chosen, skipped
