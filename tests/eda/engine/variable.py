"""A candidate variable and the three ways to load one.

Loaders return a :class:`Variable`: the dated series plus whatever provenance
the source gives us (name, description, seasonal adjustment, release date).
The provenance feeds the transform choice, so keep it when you can.
"""

from __future__ import annotations

import json
import warnings
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from helpers import data


@dataclass
class Variable:
    """A candidate variable: a dated series plus whatever provenance we have."""

    name: str
    series: pd.Series
    source: str = ""
    units: str = ""
    description: str = ""
    seasonal_adjustment: str = ""
    last_release: str | None = None
    #: The source's own ID (Valet series, StatCan vector, CSV column). Used to
    #: find the variable's entry in ``variable_notes.toml``.
    series_id: str = ""

    @property
    def slug(self) -> str:
        keep = [c if (c.isalnum() or c in "-_") else "-" for c in self.name.lower()]
        s = "".join(keep)
        while "--" in s:
            s = s.replace("--", "-")
        return s.strip("-")[:60].strip("-") or "variable"


# ---------------------------------------------------------------------------
# Loaders
# ---------------------------------------------------------------------------


def from_valet(series_id: str, start: str | None = None, end: str | None = None,
               name: str | None = None) -> Variable:
    """Load a Bank of Canada Valet series."""
    df = data.valet(series_id, start=start, end=end)
    s = df[series_id].dropna()
    meta = data.valet_meta(series_id)
    return Variable(
        name=name or meta.get("label") or series_id,
        series=s,
        source=f"Bank of Canada Valet · {series_id}",
        description=meta.get("description", ""),
        series_id=series_id,
    )


def from_statcan(vector: str, start: str | None = None,
                 name: str | None = None) -> Variable:
    """Load a Statistics Canada vector (e.g. ``v65201210``)."""
    vid = f"v{str(vector).lower().lstrip('v')}"
    df = data.statcan_vector(vid, start=start)
    s = df[vid].dropna()
    meta = data.statcan_vector_meta(vid)
    title = str(meta.get("SeriesTitleEn") or vid)
    sa = "seasonally adjusted" if "adjust" in title.lower() else ""
    # Titles are semicolon-delimited dimension members; the last few identify the
    # series, the leading ones are usually just "Canada".
    parts = [p.strip() for p in title.split(";") if p.strip()]
    short = " · ".join(parts[-2:]) if len(parts) > 1 else title
    return Variable(
        name=name or f"{vid} {short}",
        series=s,
        source=f"Statistics Canada · {vid} (table {meta.get('productId', '?')})",
        description=title,
        seasonal_adjustment=sa,
        last_release=data.statcan_last_release(vid),
        series_id=vid,
    )


#: Column names a local CSV is likely to use for its dates, in order of preference.
DATE_COLUMN_CANDIDATES = ("REF_DATE", "date", "Date", "DATE", "ref_date", "period")


def _find_date_col(df: pd.DataFrame) -> str:
    """Pick the date column of a local CSV, falling back to the first column."""
    return next((c for c in DATE_COLUMN_CANDIDATES if c in df.columns), df.columns[0])


def from_csv(path: str | Path, column: str, date_col: str | None = None,
             name: str | None = None) -> Variable:
    """Load one column of a local CSV as a dated series."""
    df = pd.read_csv(path, low_memory=False)
    if date_col is None:
        date_col = _find_date_col(df)
    if column not in df.columns:
        raise KeyError(f"column {column!r} not in {list(df.columns)[:15]}")
    s = pd.Series(
        pd.to_numeric(df[column], errors="coerce").values,
        index=pd.to_datetime(df[date_col], errors="coerce"),
    )
    s = s[~s.index.isna()].dropna().sort_index()
    s = s[~s.index.duplicated(keep="last")]
    return Variable(
        name=name or column,
        series=s,
        source=f"local file · {Path(path).name}:{column}",
        series_id=column,
    )


# ---------------------------------------------------------------------------
# Shortlist of variables already chosen
# ---------------------------------------------------------------------------


def load_shortlist(path: str | Path) -> pd.DataFrame:
    """Load already-selected variables as a wide DataFrame.

    Accepts a wide CSV (first column dates, one column per variable) or a JSON
    list of specs, e.g. ``[{"name": "CORRA", "valet": "AVG.INTWO"},
    {"name": "Unemployment", "statcan": "v2062815"}]``.
    """
    path = Path(path)
    if path.suffix.lower() == ".json":
        specs = json.loads(path.read_text())
        cols = {}
        for spec in specs:
            name = spec.get("name") or spec.get("valet") or spec.get("statcan")
            try:
                if spec.get("valet"):
                    cols[name] = from_valet(spec["valet"]).series
                elif spec.get("statcan"):
                    cols[name] = from_statcan(spec["statcan"]).series
                elif spec.get("csv"):
                    cols[name] = from_csv(spec["csv"], spec["column"], spec.get("date_col")).series
            except Exception as e:
                warnings.warn(f"shortlist entry {name!r} failed to load: {e}")
        return pd.DataFrame(cols).sort_index()

    df = pd.read_csv(path, low_memory=False)
    date_col = _find_date_col(df)
    df.index = pd.to_datetime(df[date_col], errors="coerce")
    df = df.drop(columns=[date_col])
    df = df[~df.index.isna()].apply(pd.to_numeric, errors="coerce")
    return df.sort_index()
