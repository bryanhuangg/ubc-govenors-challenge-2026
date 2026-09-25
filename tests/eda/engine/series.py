"""Frequency inference, frequency alignment, and the named transforms."""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd

from .config import MIN_TRANSFORM_OBS

# ---------------------------------------------------------------------------
# Frequency
# ---------------------------------------------------------------------------

#: (max median spacing in days, code, label, periods per year)
_FREQ_TABLE = [
    (3.0, "D", "daily / business daily", 252),
    (10.0, "W", "weekly", 52),
    (20.0, "SM", "semi-monthly", 24),
    (45.0, "M", "monthly", 12),
    (135.0, "Q", "quarterly", 4),
    (250.0, "SA", "semi-annual", 2),
    (450.0, "A", "annual", 1),
]


def infer_frequency(index: pd.DatetimeIndex) -> dict:
    """Infer frequency from the median spacing of observations.

    ``pd.infer_freq`` gives up on business-daily and on series with holiday
    gaps, which is most of what we use, so go by median spacing instead.
    """
    if len(index) < 3:
        return {"code": "?", "label": "unknown", "periods_per_year": 0, "median_days": None}
    gaps = np.diff(index.values).astype("timedelta64[D]").astype(float)
    median_days = float(np.median(gaps))
    for limit, code, label, ppy in _FREQ_TABLE:
        if median_days <= limit:
            return {
                "code": code,
                "label": label,
                "periods_per_year": ppy,
                "median_days": median_days,
                "pandas_guess": _safe_infer(index),
            }
    return {
        "code": "?",
        "label": f"irregular (median gap {median_days:.0f}d)",
        "periods_per_year": 0,
        "median_days": median_days,
        "pandas_guess": _safe_infer(index),
    }


#: What one period is called at each frequency label, for sentences like "leads by 9 months".
_PERIOD_UNIT = {
    "daily / business daily": "business day", "weekly": "week", "semi-monthly": "half-month",
    "monthly": "month", "quarterly": "quarter", "semi-annual": "half-year", "annual": "year",
}


def periods(n: float, freq_label: str) -> str:
    """``periods(9, "monthly")`` is ``"9 months"``; unknown frequencies say "periods"."""
    unit = _PERIOD_UNIT.get(freq_label, "period")
    n_str = f"{n:g}"
    return f"{n_str} {unit}" if abs(n) == 1 else f"{n_str} {unit}s"


def _safe_infer(index: pd.DatetimeIndex) -> str | None:
    try:
        return pd.infer_freq(index)
    except (ValueError, TypeError):
        return None


#: Resample rule per frequency code, for aligning a variable with a target.
_RESAMPLE_RULE = {"D": "D", "W": "W", "SM": "SMS", "M": "MS", "Q": "QS", "SA": "2QS", "A": "YS"}
_COARSENESS = {"D": 0, "W": 1, "SM": 2, "M": 3, "Q": 4, "SA": 5, "A": 6, "?": 3}


def align_frequency(a: pd.Series, b: pd.Series) -> tuple[pd.Series, pd.Series, dict]:
    """Resample both series to the coarser of their two frequencies.

    Never upsamples: inventing observations between quarterly prints would
    manufacture correlation that isn't in the data.
    """
    fa, fb = infer_frequency(a.index), infer_frequency(b.index)
    coarser = fa if _COARSENESS.get(fa["code"], 3) >= _COARSENESS.get(fb["code"], 3) else fb
    rule = _RESAMPLE_RULE.get(coarser["code"], "MS")
    return (
        a.resample(rule).mean().dropna(),
        b.resample(rule).mean().dropna(),
        coarser,
    )


# ---------------------------------------------------------------------------
# Transformations
# ---------------------------------------------------------------------------

TRANSFORM_LABELS = {
    "level": "level",
    "log": "log level",
    "diff": "first difference",
    "log_diff": "Δlog ×100",
    "pct": "% change, period over period",
    "saar": "% change, annualised (SAAR)",
    "yoy": "% change, year over year",
    "diff2": "second difference",
}


def transform(s: pd.Series, kind: str, ppy: int) -> pd.Series:
    """Apply a named transform. ``ppy`` is periods per year."""
    if kind == "level":
        return s
    if kind == "log":
        return np.log(s) if (s > 0).all() else pd.Series(dtype=float)
    if kind == "diff":
        return s.diff()
    if kind == "diff2":
        return s.diff().diff()
    if kind == "log_diff":
        return np.log(s).diff() * 100 if (s > 0).all() else pd.Series(dtype=float)
    if kind == "pct":
        return s.pct_change() * 100
    if kind == "saar":
        if ppy < 2:
            return pd.Series(dtype=float)
        ratio = s / s.shift(1)
        return (np.sign(ratio) * np.abs(ratio) ** ppy - 1) * 100 if (s > 0).all() else pd.Series(dtype=float)
    if kind == "yoy":
        if ppy < 2:
            return pd.Series(dtype=float)
        return s.pct_change(ppy) * 100
    raise ValueError(f"unknown transform {kind!r}")


def transform_panel(s: pd.Series, ppy: int) -> dict[str, pd.Series]:
    """Build every transform that is defined for this series, dropping empties."""
    out = {}
    for kind in TRANSFORM_LABELS:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            try:
                t = transform(s, kind, ppy).replace([np.inf, -np.inf], np.nan).dropna()
            except Exception:
                continue
        if len(t) >= MIN_TRANSFORM_OBS:
            out[kind] = t
    return out
