"""Exploratory data analysis for a single candidate macro variable.

Point this at a series and it answers the question that actually matters when
building the Governor's Challenge forecast: *does this variable earn a slot in
the model, and in what form?*

It reports data quality and publication lag, picks a transform, establishes the
order of integration, checks seasonality and persistence, flags outliers and
structural breaks, measures lead/lag and predictive power against the policy
targets, and checks redundancy against variables already on the shortlist.

Command line
------------
    python -m govchallenge.eda valet V39079 --start 2000-01-01
    python -m govchallenge.eda statcan v65201210 --targets cpi,rate
    python -m govchallenge.eda csv data/raw/x.csv --column starts --date-col REF_DATE

Python
------
    from govchallenge import eda
    var = eda.from_valet("FXUSDCAD", start="2000-01-01")
    result = eda.analyze(var)
    print(result["verdict"]["recommended_transform"])
"""

from __future__ import annotations

import contextlib
import io
import json
import warnings
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

from . import data

REPO = Path(__file__).resolve().parents[2]

#: Dates the Bank's own commentary keeps returning to, so judges will too.
BREAK_DATES = {
    "2008-09 financial crisis": "2008-09-01",
    "COVID-19 shock": "2020-03-01",
    "2022 tightening cycle": "2022-03-01",
}

#: Sub-samples used for descriptive stats. COVID otherwise poisons every moment.
SUBSAMPLES = {
    "pre-2020": (None, "2019-12-31"),
    "2020-2021": ("2020-01-01", "2021-12-31"),
    "post-2022": ("2022-01-01", None),
}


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

    @property
    def slug(self) -> str:
        keep = [c if (c.isalnum() or c in "-_") else "-" for c in self.name.lower()]
        s = "".join(keep)
        while "--" in s:
            s = s.replace("--", "-")
        return s.strip("-")[:60].strip("-") or "variable"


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
# Loaders
# ---------------------------------------------------------------------------


def from_valet(series_id: str, start: str | None = None, end: str | None = None,
               name: str | None = None) -> Variable:
    """Load a Bank of Canada Valet series."""
    df = data.valet(series_id, start=start, end=end)
    s = df[series_id].dropna()
    meta = _valet_meta(series_id)
    return Variable(
        name=name or meta.get("label") or series_id,
        series=s,
        source=f"Bank of Canada Valet · {series_id}",
        description=meta.get("description", ""),
    )


def _valet_meta(series_id: str) -> dict:
    import requests

    try:
        r = requests.get(f"{data.VALET}/series/{series_id}/json", timeout=30)
        r.raise_for_status()
        return r.json().get("seriesDetails", {})
    except Exception:
        return {}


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
    )


def from_csv(path: str | Path, column: str, date_col: str | None = None,
             name: str | None = None) -> Variable:
    """Load one column of a local CSV as a dated series."""
    df = pd.read_csv(path, low_memory=False)
    if date_col is None:
        for cand in ("REF_DATE", "date", "Date", "DATE", "ref_date", "period"):
            if cand in df.columns:
                date_col = cand
                break
    if date_col is None:
        date_col = df.columns[0]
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
        if len(t) >= 12:
            out[kind] = t
    return out


# ---------------------------------------------------------------------------
# Block 2 — coverage, data quality, timeliness
# ---------------------------------------------------------------------------


def coverage(var: Variable, freq: dict) -> dict:
    """Span, gaps, duplicates, flat runs, and how stale the last print is.

    Publication lag matters as much as fit: a variable that tracks CPI
    beautifully but arrives sixty days late is close to useless for a nowcast.
    """
    s = var.series
    idx = pd.DatetimeIndex(s.index)
    ppy = freq["periods_per_year"] or 12
    median_days = freq["median_days"] or 30.0

    if len(idx) > 1:
        if freq["code"] == "D":
            # Business-daily series skip weekends and holidays by construction;
            # counting calendar days would flag every Monday as a gap.
            days = idx.values.astype("datetime64[D]")
            gaps = np.busday_count(days[:-1], days[1:]).astype(float)
            threshold = 4.0
        else:
            gaps = np.diff(idx.values).astype("timedelta64[D]").astype(float)
            threshold = 2.5 * median_days
    else:
        gaps, threshold = np.array([]), 1.0
    big = np.where(gaps > threshold)[0]
    gap_list = [
        {
            "after": str(idx[i].date()),
            "before": str(idx[i + 1].date()),
            "days": float(gaps[i]),
            "missing_periods": int(gaps[i]) - 1 if freq["code"] == "D"
            else int(round(gaps[i] / median_days)) - 1,
        }
        for i in big[:10]
    ]

    flat = (s.diff() == 0).astype(int)
    runs, cur = [], 0
    for v in flat.values:
        cur = cur + 1 if v else 0
        runs.append(cur)
    longest_flat = int(max(runs)) if runs else 0

    today = pd.Timestamp(datetime.now().date())
    lag_days = float((today - idx[-1]).days)

    return {
        "n_obs": int(len(s)),
        "start": str(idx[0].date()),
        "end": str(idx[-1].date()),
        "years_of_history": round(float((idx[-1] - idx[0]).days) / 365.25, 1),
        "expected_periods": _expected_periods(idx, freq, median_days),
        "missing_periods": max(0, _expected_periods(idx, freq, median_days) - len(s)),
        "n_gaps": int(len(big)),
        "gaps": gap_list,
        "duplicate_dates": int(pd.Index(idx).duplicated().sum()),
        "monotonic": bool(idx.is_monotonic_increasing),
        "longest_flat_run": longest_flat,
        "zero_variance": bool(float(s.std()) == 0.0),
        "last_observation": str(idx[-1].date()),
        "staleness_days": lag_days,
        "staleness_periods": round(lag_days / median_days, 1),
        "last_release": var.last_release,
        "publication_lag_days": _pub_lag(var, idx[-1]),
        "obs_per_year_implied": ppy,
    }


def _expected_periods(idx: pd.DatetimeIndex, freq: dict, median_days: float) -> int:
    """How many observations the span should contain at this frequency."""
    if freq["code"] == "D":
        days = idx.values.astype("datetime64[D]")
        return int(np.busday_count(days[0], days[-1])) + 1
    return int(round((idx[-1] - idx[0]).days / median_days)) + 1


def _pub_lag(var: Variable, last_ref: pd.Timestamp) -> float | None:
    """Days between the reference period and when that print was released."""
    if not var.last_release:
        return None
    try:
        rel = pd.Timestamp(var.last_release).tz_localize(None)
    except (ValueError, TypeError):
        return None
    return float((rel - last_ref).days)


# ---------------------------------------------------------------------------
# Block 3 — descriptive statistics
# ---------------------------------------------------------------------------


def describe(s: pd.Series) -> dict:
    """Moments plus a normality test, for one series."""
    from scipy import stats as sps

    x = s.dropna()
    if len(x) < 8:
        return {"n": int(len(x))}
    jb_stat, jb_p = sps.jarque_bera(x)
    return {
        "n": int(len(x)),
        "mean": float(x.mean()),
        "std": float(x.std()),
        "min": float(x.min()),
        "p25": float(x.quantile(0.25)),
        "median": float(x.median()),
        "p75": float(x.quantile(0.75)),
        "max": float(x.max()),
        "skew": float(sps.skew(x)),
        "excess_kurtosis": float(sps.kurtosis(x)),
        "jarque_bera_p": float(jb_p),
        "normal_at_5pct": bool(jb_p > 0.05),
    }


def describe_subsamples(s: pd.Series) -> dict:
    """Same moments over pre-COVID, COVID, and post-2022 windows."""
    out = {"full": describe(s)}
    for label, (lo, hi) in SUBSAMPLES.items():
        window = s.loc[pd.Timestamp(lo) if lo else None : pd.Timestamp(hi) if hi else None]
        out[label] = describe(window)
    return out


# ---------------------------------------------------------------------------
# Block 4 — stationarity and order of integration
# ---------------------------------------------------------------------------


def stationarity(s: pd.Series) -> dict:
    """ADF and KPSS, each in constant-only and constant-plus-trend form.

    They test opposite nulls, so agreement is what makes the call trustworthy:
    ADF rejects *and* KPSS fails to reject means stationary.
    """
    from statsmodels.tsa.stattools import adfuller, kpss

    x = s.dropna()
    out: dict = {"n": int(len(x))}
    if len(x) < 20 or float(x.std()) == 0.0:
        out["error"] = "too few observations or zero variance"
        return out

    for reg, label in (("c", "constant"), ("ct", "constant+trend")):
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", FutureWarning)
                stat, p, lags, nobs, crit, _ = adfuller(x, regression=reg, autolag="AIC")
            out[f"adf_{reg}"] = {
                "stat": float(stat), "pvalue": float(p), "used_lags": int(lags),
                "rejects_unit_root_5pct": bool(p < 0.05),
            }
        except Exception as e:
            out[f"adf_{reg}"] = {"error": str(e)}

    for reg, label in (("c", "level"), ("ct", "trend")):
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                stat, p, lags, crit = kpss(x, regression=reg, nlags="auto")
            out[f"kpss_{reg}"] = {
                "stat": float(stat), "pvalue": float(p), "used_lags": int(lags),
                "rejects_stationarity_5pct": bool(p < 0.05),
            }
        except Exception as e:
            out[f"kpss_{reg}"] = {"error": str(e)}

    out["verdict"] = _stationarity_verdict(out)
    return out


def _stationarity_verdict(r: dict) -> str:
    adf = r.get("adf_c", {})
    kps = r.get("kpss_c", {})
    adf_ok = adf.get("rejects_unit_root_5pct")
    kpss_ok = kps.get("rejects_stationarity_5pct") is False
    if adf_ok and kpss_ok:
        return "stationary (both tests agree)"
    if adf_ok and not kpss_ok:
        return "conflicting (ADF says stationary, KPSS disagrees) — likely trend-stationary or near-unit-root"
    if not adf_ok and kpss_ok:
        return "conflicting (ADF says unit root, KPSS says stationary) — treat as borderline"
    return "non-stationary (both tests agree)"


def integration_order(panel: dict[str, pd.Series]) -> dict:
    """Walk level → difference → second difference and report where it settles."""
    ladder = [("level", "I(0)"), ("diff", "I(1)"), ("diff2", "I(2)")]
    results, order = {}, None
    for kind, label in ladder:
        if kind not in panel:
            continue
        r = stationarity(panel[kind])
        results[kind] = r
        if order is None and r.get("verdict", "").startswith("stationary"):
            order = label
    return {
        "tests": results,
        "order": order or "I(2) or higher / inconclusive",
        "note": "Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.",
    }


# ---------------------------------------------------------------------------
# Block 5 — seasonality
# ---------------------------------------------------------------------------


def seasonality(s: pd.Series, ppy: int) -> dict:
    """STL seasonal strength plus a seasonal-dummy F-test."""
    from statsmodels.tsa.seasonal import STL

    x = s.dropna()
    if ppy < 4 or len(x) < 3 * ppy:
        return {"applicable": False, "reason": f"needs >= {3 * ppy} obs at {ppy}/yr, have {len(x)}"}

    out: dict = {"applicable": True, "period": ppy}
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            stl = STL(x, period=ppy, robust=True).fit()
        var_resid = float(np.var(stl.resid))
        var_seas_resid = float(np.var(stl.seasonal + stl.resid))
        var_trend_resid = float(np.var(stl.trend + stl.resid))
        out["seasonal_strength"] = round(max(0.0, 1 - var_resid / var_seas_resid), 3) if var_seas_resid > 0 else 0.0
        out["trend_strength"] = round(max(0.0, 1 - var_resid / var_trend_resid), 3) if var_trend_resid > 0 else 0.0
        out["_components"] = {
            "trend": stl.trend, "seasonal": stl.seasonal, "resid": stl.resid,
        }
    except Exception as e:
        out["stl_error"] = str(e)

    out.update(_seasonal_dummy_test(x, ppy))
    strength = out.get("seasonal_strength", 0.0)
    if strength >= 0.64:
        out["verdict"] = "strong seasonality — use the SA vintage, deseasonalise, or work in y/y terms"
    elif strength >= 0.3:
        out["verdict"] = "moderate seasonality — check whether the source is already SA"
    else:
        out["verdict"] = "little seasonality — series looks seasonally adjusted or naturally smooth"
    return out


def _seasonal_dummy_test(x: pd.Series, ppy: int) -> dict:
    """F-test on period-of-year dummies, run on the differenced series."""
    import statsmodels.api as sm

    d = x.diff().dropna()
    if len(d) < 2 * ppy + 5:
        return {}
    if ppy == 12:
        period = pd.DatetimeIndex(d.index).month
    elif ppy == 4:
        period = pd.DatetimeIndex(d.index).quarter
    else:
        return {}
    dummies = pd.get_dummies(pd.Series(period, index=d.index), drop_first=True).astype(float)
    try:
        model = sm.OLS(d.values, sm.add_constant(dummies.values)).fit()
        return {
            "seasonal_dummy_F": float(model.fvalue),
            "seasonal_dummy_p": float(model.f_pvalue),
            "seasonal_at_5pct": bool(model.f_pvalue < 0.05),
        }
    except Exception:
        return {}


# ---------------------------------------------------------------------------
# Block 6 — persistence
# ---------------------------------------------------------------------------


def persistence(s: pd.Series, ppy: int) -> dict:
    """ACF/PACF, AR(1) persistence, shock half-life, and a suggested lag order."""
    from statsmodels.tsa.stattools import acf, pacf
    from statsmodels.tsa.ar_model import ar_select_order

    x = s.dropna()
    n = len(x)
    if n < 20:
        return {"error": "too few observations"}

    nlags = int(min(max(2 * ppy, 12), max(2, n // 3)))
    out: dict = {"nlags": nlags}
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", FutureWarning)
            a, aconf = acf(x, nlags=nlags, alpha=0.05, fft=True)
            p, pconf = pacf(x, nlags=min(nlags, n // 2 - 1), alpha=0.05)
        out["acf"] = [float(v) for v in a]
        out["acf_lo"] = [float(v) for v in aconf[:, 0]]
        out["acf_hi"] = [float(v) for v in aconf[:, 1]]
        out["pacf"] = [float(v) for v in p]
        out["pacf_lo"] = [float(v) for v in pconf[:, 0]]
        out["pacf_hi"] = [float(v) for v in pconf[:, 1]]
        out["ar1"] = float(a[1])
        phi = float(a[1])
        out["shock_half_life_periods"] = (
            round(float(np.log(0.5) / np.log(abs(phi))), 1) if 0 < abs(phi) < 1 else None
        )
    except Exception as e:
        out["acf_error"] = str(e)

    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            maxlag = int(min(ppy, max(1, n // 10)))
            sel = ar_select_order(x, maxlag=maxlag, ic="bic", old_names=False)
            out["suggested_ar_lags_bic"] = int(max(sel.ar_lags)) if sel.ar_lags else 0
    except Exception as e:
        out["ar_order_error"] = str(e)

    ljung = _ljung_box(x, min(nlags, 10))
    if ljung:
        out.update(ljung)
    return out


def _ljung_box(x: pd.Series, lags: int) -> dict:
    from statsmodels.stats.diagnostic import acorr_ljungbox

    try:
        r = acorr_ljungbox(x, lags=[lags], return_df=True)
        return {
            "ljung_box_lag": int(lags),
            "ljung_box_p": float(r["lb_pvalue"].iloc[0]),
            "serially_correlated_at_5pct": bool(r["lb_pvalue"].iloc[0] < 0.05),
        }
    except Exception:
        return {}


# ---------------------------------------------------------------------------
# Block 7 — outliers and structural breaks
# ---------------------------------------------------------------------------


def outliers(s: pd.Series, threshold: float = 4.0) -> dict:
    """Median/MAD robust z-scores. Mean/SD would be dragged around by 2020 itself."""
    x = s.dropna()
    med = float(x.median())
    mad = float(np.median(np.abs(x - med)))
    if mad == 0:
        scale = float(x.std())
        z = (x - med) / scale if scale else pd.Series(0.0, index=x.index)
        method = "std (MAD was zero)"
    else:
        z = 0.6745 * (x - med) / mad
        method = "median/MAD"
    flagged = z[np.abs(z) > threshold].sort_values(key=np.abs, ascending=False)
    return {
        "method": method,
        "threshold": threshold,
        "n_flagged": int(len(flagged)),
        "share_flagged": round(float(len(flagged)) / len(x), 4),
        "top": [
            {"date": str(pd.Timestamp(d).date()), "value": float(x.loc[d]), "robust_z": round(float(v), 2)}
            for d, v in flagged.head(12).items()
        ],
    }


def structural_breaks(s: pd.Series, ppy: int) -> dict:
    """CUSUM on OLS residuals, plus Chow tests at the dates judges ask about."""
    import statsmodels.api as sm
    from statsmodels.stats.diagnostic import breaks_cusumolsresid

    x = s.dropna()
    out: dict = {}
    if len(x) < 30:
        return {"error": "too few observations"}

    lagged = pd.concat([x, x.shift(1)], axis=1, sort=True).dropna()
    y, X = lagged.iloc[:, 0].values, sm.add_constant(lagged.iloc[:, 1].values)
    try:
        resid = sm.OLS(y, X).fit().resid
        stat, p, _ = breaks_cusumolsresid(resid, ddof=X.shape[1])
        out["cusum"] = {
            "stat": float(stat),
            "pvalue": float(p),
            "break_at_5pct": bool(p < 0.05),
        }
    except Exception as e:
        out["cusum"] = {"error": str(e)}

    out["chow"] = {}
    for label, date in BREAK_DATES.items():
        out["chow"][label] = _chow(lagged, pd.Timestamp(date))

    out["rolling"] = _rolling_moments(x, ppy)
    flagged = [k for k, v in out["chow"].items() if v.get("break_at_5pct")]
    out["verdict"] = (
        f"structural break indicated at: {', '.join(flagged)}" if flagged
        else "no break detected at the tested dates"
    )
    return out


def _chow(lagged: pd.DataFrame, cut: pd.Timestamp) -> dict:
    """Chow test for an AR(1) coefficient shift at ``cut``."""
    import statsmodels.api as sm
    from scipy import stats as sps

    y = lagged.iloc[:, 0]
    x = lagged.iloc[:, 1]
    pre_mask, post_mask = y.index < cut, y.index >= cut
    k = 2
    if pre_mask.sum() < k + 8 or post_mask.sum() < k + 8:
        return {"error": "not enough observations on one side of the break"}
    try:
        full = sm.OLS(y.values, sm.add_constant(x.values)).fit()
        pre = sm.OLS(y[pre_mask].values, sm.add_constant(x[pre_mask].values)).fit()
        post = sm.OLS(y[post_mask].values, sm.add_constant(x[post_mask].values)).fit()
        rss_p, rss_1, rss_2 = full.ssr, pre.ssr, post.ssr
        n = len(y)
        denom = (rss_1 + rss_2) / (n - 2 * k)
        if denom <= 0:
            return {"error": "degenerate residual variance"}
        f = ((rss_p - (rss_1 + rss_2)) / k) / denom
        p = float(1 - sps.f.cdf(f, k, n - 2 * k))
        return {
            "F": round(float(f), 3), "pvalue": round(p, 4),
            "break_at_5pct": bool(p < 0.05),
            "n_pre": int(pre_mask.sum()), "n_post": int(post_mask.sum()),
        }
    except Exception as e:
        return {"error": str(e)}


def _rolling_moments(x: pd.Series, ppy: int) -> dict:
    window = max(int(3 * ppy), 12)
    if len(x) < window + 5:
        return {}
    rm, rs = x.rolling(window).mean().dropna(), x.rolling(window).std().dropna()
    return {
        "window_periods": window,
        "mean_range": [round(float(rm.min()), 4), round(float(rm.max()), 4)],
        "std_range": [round(float(rs.min()), 4), round(float(rs.max()), 4)],
        "std_ratio_max_min": round(float(rs.max() / rs.min()), 2) if float(rs.min()) > 0 else None,
        "_mean": rm, "_std": rs,
    }


# ---------------------------------------------------------------------------
# Block 9 — relationship to the policy targets
# ---------------------------------------------------------------------------


def cross_correlation(var: pd.Series, tgt: pd.Series, max_lag: int) -> dict:
    """Correlation of the variable against a target across leads and lags.

    Convention: a **positive lead k** means ``var`` at t−k lines up with the
    target at t, i.e. the variable *leads* the target by k periods, which is
    what makes it useful for forecasting rather than merely describing.
    """
    a, b = var.align(tgt, join="inner")
    if len(a) < 24:
        return {"error": f"only {len(a)} overlapping observations"}

    rows = []
    for k in range(-max_lag, max_lag + 1):
        shifted = a.shift(k)
        pair = pd.concat([shifted, b], axis=1, sort=True).dropna()
        if len(pair) < 12:
            continue
        r = float(pair.iloc[:, 0].corr(pair.iloc[:, 1]))
        if np.isfinite(r):
            rows.append({"lead": k, "corr": round(r, 4), "n": int(len(pair))})

    if not rows:
        return {"error": "no usable overlap"}
    peak = max(rows, key=lambda d: abs(d["corr"]))
    contemp = next((d["corr"] for d in rows if d["lead"] == 0), None)
    return {
        "n_overlap": int(len(a)),
        "overlap_start": str(a.index[0].date()),
        "overlap_end": str(a.index[-1].date()),
        "contemporaneous_corr": contemp,
        "peak_lead": peak["lead"],
        "peak_corr": peak["corr"],
        "leads_target": bool(peak["lead"] > 0),
        "profile": rows,
    }


def granger(var: pd.Series, tgt: pd.Series, max_lag: int) -> dict:
    """Does the variable's history improve a forecast built on the target's own?"""
    from statsmodels.tsa.stattools import grangercausalitytests

    pair = pd.concat([tgt, var], axis=1, keys=["target", "var"], sort=True).dropna()
    if len(pair) < 4 * max_lag + 20:
        return {"error": f"needs ~{4 * max_lag + 20} joint observations, have {len(pair)}"}
    try:
        # statsmodels prints a full test dump to stdout; we only want the numbers.
        with warnings.catch_warnings(), contextlib.redirect_stdout(io.StringIO()):
            warnings.simplefilter("ignore")
            res = grangercausalitytests(pair[["target", "var"]], maxlag=max_lag)
        per_lag = {
            int(k): round(float(v[0]["ssr_ftest"][1]), 4) for k, v in res.items()
        }
        best = min(per_lag, key=per_lag.get)
        return {
            "pvalue_by_lag": per_lag,
            "best_lag": int(best),
            "best_pvalue": per_lag[best],
            "causes_at_5pct": bool(per_lag[best] < 0.05),
            "note": "Granger causality is predictive precedence, not economic causation.",
        }
    except Exception as e:
        return {"error": str(e)}


def rolling_correlation(var: pd.Series, tgt: pd.Series, ppy: int, years: int = 5) -> dict:
    """Is the relationship stable, or an artifact of one decade?"""
    a, b = var.align(tgt, join="inner")
    window = max(int(years * ppy), 12)
    if len(a) < window + 8:
        return {"error": f"needs {window + 8} overlapping observations, have {len(a)}"}
    rc = a.rolling(window).corr(b).dropna()
    if rc.empty:
        return {"error": "rolling correlation undefined"}
    return {
        "window_periods": window,
        "window_years": years,
        "min": round(float(rc.min()), 3),
        "max": round(float(rc.max()), 3),
        "latest": round(float(rc.iloc[-1]), 3),
        "mean": round(float(rc.mean()), 3),
        "sign_flips": int((np.sign(rc).diff().fillna(0) != 0).sum()),
        "stable": bool(rc.min() * rc.max() > 0 and (rc.max() - rc.min()) < 0.6),
        "_series": rc,
    }


def predictive_regression(var: pd.Series, tgt: pd.Series, horizons: list[int]) -> dict:
    """Regress target_{t+h} on variable_t with HAC errors, benchmarked on an AR(1).

    The incremental R² over the AR benchmark is the number that decides whether
    a variable is carrying information or just riding the target's own inertia.
    """
    import statsmodels.api as sm

    out = {}
    for h in horizons:
        pair = pd.concat(
            [tgt.shift(-h), var, tgt], axis=1, keys=["y_fwd", "x", "y_now"], sort=True
        ).dropna()
        if len(pair) < 30:
            out[h] = {"error": f"only {len(pair)} usable observations"}
            continue
        try:
            y = pair["y_fwd"].values
            X_ar = sm.add_constant(pair[["y_now"]].values)
            X_full = sm.add_constant(pair[["y_now", "x"]].values)
            hac = {"cov_type": "HAC", "cov_kwds": {"maxlags": max(h, 1)}}
            ar = sm.OLS(y, X_ar).fit(**hac)
            full = sm.OLS(y, X_full).fit(**hac)
            out[h] = {
                "n": int(len(pair)),
                "ar_benchmark_r2": round(float(ar.rsquared), 4),
                "with_variable_r2": round(float(full.rsquared), 4),
                "incremental_r2": round(float(full.rsquared - ar.rsquared), 4),
                "coef": round(float(full.params[2]), 5),
                "hac_tstat": round(float(full.tvalues[2]), 3),
                "hac_pvalue": round(float(full.pvalues[2]), 4),
                "significant_at_5pct": bool(full.pvalues[2] < 0.05),
            }
        except Exception as e:
            out[h] = {"error": str(e)}
    return out


def oos_gain(var: pd.Series, tgt: pd.Series, horizon: int, min_train: int = 60) -> dict:
    """Expanding-window pseudo out-of-sample RMSE, AR(1) vs AR(1)+variable.

    In-sample R² rewards overfitting; this does not. A ratio below 1 means the
    variable genuinely helped on data the regression had not seen.
    """
    import statsmodels.api as sm

    pair = pd.concat(
        [tgt.shift(-horizon), var, tgt], axis=1, keys=["y_fwd", "x", "y_now"], sort=True
    ).dropna()
    n = len(pair)
    if n < min_train + 20:
        return {"error": f"needs {min_train + 20} observations, have {n}"}

    err_ar, err_full = [], []
    for t in range(min_train, n):
        train, test = pair.iloc[:t], pair.iloc[t]
        y = train["y_fwd"].values
        try:
            ar = sm.OLS(y, sm.add_constant(train[["y_now"]].values)).fit()
            full = sm.OLS(y, sm.add_constant(train[["y_now", "x"]].values)).fit()
            p_ar = float(ar.params[0] + ar.params[1] * test["y_now"])
            p_full = float(full.params[0] + full.params[1] * test["y_now"] + full.params[2] * test["x"])
        except Exception:
            continue
        err_ar.append(test["y_fwd"] - p_ar)
        err_full.append(test["y_fwd"] - p_full)

    if len(err_ar) < 10:
        return {"error": "too few out-of-sample points"}
    rmse_ar = float(np.sqrt(np.mean(np.square(err_ar))))
    rmse_full = float(np.sqrt(np.mean(np.square(err_full))))
    ratio = rmse_full / rmse_ar if rmse_ar > 0 else float("nan")
    return {
        "horizon": horizon,
        "n_oos": len(err_ar),
        "rmse_ar_benchmark": round(rmse_ar, 4),
        "rmse_with_variable": round(rmse_full, 4),
        "rmse_ratio": round(float(ratio), 4),
        "beats_benchmark": bool(ratio < 1.0),
        "improvement_pct": round(float((1 - ratio) * 100), 2),
    }


def relate(var_series: pd.Series, tgt_series: pd.Series, label: str,
           max_lag: int, horizons: list[int]) -> dict:
    """Run the whole relationship battery for one target."""
    a, b, freq = align_frequency(var_series, tgt_series)
    ppy = freq["periods_per_year"] or 12
    lag = max(2, min(max_lag, len(a) // 6))
    result = {
        "target": label,
        "aligned_frequency": freq["label"],
        "cross_correlation": cross_correlation(a, b, lag),
        "granger": granger(a, b, max(1, min(lag, 12))),
        "rolling_correlation": rolling_correlation(a, b, ppy),
        "predictive_regression": predictive_regression(a, b, horizons),
    }
    result["oos"] = {h: oos_gain(a, b, h, min_train=max(40, 4 * ppy)) for h in horizons}
    result["summary"] = _relationship_summary(result)
    return result


def _relationship_summary(r: dict) -> str:
    xc = r.get("cross_correlation", {})
    if "error" in xc:
        return f"not comparable: {xc['error']}"
    lead, corr = xc.get("peak_lead"), xc.get("peak_corr")
    direction = (
        f"leads by {lead}" if lead and lead > 0
        else (f"lags by {abs(lead)}" if lead else "moves contemporaneously with")
    )
    bits = [f"peak |ρ| = {abs(corr):.2f} ({direction} periods)"]
    g = r.get("granger", {})
    if g.get("causes_at_5pct"):
        bits.append(f"Granger-causes at lag {g['best_lag']} (p={g['best_pvalue']})")
    elif "best_pvalue" in g:
        bits.append(f"no Granger causality (best p={g['best_pvalue']})")
    wins = [h for h, v in r.get("oos", {}).items() if v.get("beats_benchmark")]
    bits.append(
        f"beats the AR benchmark out-of-sample at h={wins}" if wins
        else "does not beat the AR benchmark out-of-sample"
    )
    rc = r.get("rolling_correlation", {})
    if "stable" in rc:
        bits.append("relationship stable" if rc["stable"] else "relationship unstable over time")
    return "; ".join(bits)


# ---------------------------------------------------------------------------
# Block 10 — redundancy against the existing shortlist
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
    date_col = next(
        (c for c in ("REF_DATE", "date", "Date", "DATE", "ref_date", "period") if c in df.columns),
        df.columns[0],
    )
    df.index = pd.to_datetime(df[date_col], errors="coerce")
    df = df.drop(columns=[date_col])
    df = df[~df.index.isna()].apply(pd.to_numeric, errors="coerce")
    return df.sort_index()


def redundancy(var_series: pd.Series, shortlist: pd.DataFrame, name: str) -> dict:
    """Correlation and VIF of the candidate against variables already chosen.

    Three proxies for the same thing inflate a VAR's parameter count without
    adding information, and the collinearity makes the impulse responses you
    present unstable.
    """
    if shortlist is None or shortlist.empty:
        return {"applicable": False, "reason": "no shortlist supplied"}

    cols = {}
    for col in shortlist.columns:
        a, b, _ = align_frequency(var_series, shortlist[col].dropna())
        pair = pd.concat([a, b], axis=1, sort=True).dropna()
        if len(pair) >= 24:
            cols[col] = pair
    if not cols:
        return {"applicable": False, "reason": "no shortlist variable overlaps enough"}

    corrs = [
        {
            "variable": col,
            "corr": round(float(pair.iloc[:, 0].corr(pair.iloc[:, 1])), 4),
            "n": int(len(pair)),
        }
        for col, pair in cols.items()
    ]
    corrs.sort(key=lambda d: -abs(d["corr"]))

    vif = _vif(var_series, shortlist, name)
    worst = corrs[0]
    if abs(worst["corr"]) > 0.9:
        verdict = f"near-duplicate of {worst['variable']} (ρ={worst['corr']}) — including both adds little"
    elif abs(worst["corr"]) > 0.7:
        verdict = f"substantially overlaps {worst['variable']} (ρ={worst['corr']}) — justify keeping both"
    else:
        verdict = "adds independent variation to the shortlist"

    return {
        "applicable": True,
        "n_shortlist": len(cols),
        "correlations": corrs,
        "max_abs_corr": abs(worst["corr"]),
        "most_similar": worst["variable"],
        "vif": vif,
        "verdict": verdict,
    }


def _vif(var_series: pd.Series, shortlist: pd.DataFrame, name: str) -> dict:
    """Variance inflation factor of the candidate regressed on the shortlist."""
    import statsmodels.api as sm

    frame = shortlist.copy()
    frame[name] = var_series
    frame = frame.dropna()
    if len(frame) < 3 * frame.shape[1] + 10 or frame.shape[1] < 2:
        return {"error": "not enough joint observations for a VIF"}
    try:
        y = frame[name].values
        X = sm.add_constant(frame.drop(columns=[name]).values)
        r2 = sm.OLS(y, X).fit().rsquared
        v = 1.0 / (1.0 - r2) if r2 < 1 else float("inf")
        return {
            "vif": round(float(v), 2),
            "r2_on_shortlist": round(float(r2), 4),
            "n": int(len(frame)),
            "concerning": bool(v > 5),
            "note": "VIF > 5 means the shortlist already explains most of this variable.",
        }
    except Exception as e:
        return {"error": str(e)}


# ---------------------------------------------------------------------------
# Transform choice and overall verdict
# ---------------------------------------------------------------------------

#: What the Bank reports each kind of series as, which is how judges expect it.
PRESENTATION_CONVENTION = {
    "yoy": "CPI inflation is presented y/y",
    "saar": "GDP growth is presented q/q at annual rates",
    "level": "rates and ratios are presented in levels",
}


#: Phrases that say outright that a series is already a rate of change. These win
#: over everything else: "percentage change in the Consumer Price Index" is a rate,
#: even though it names an index.
_PERCENT_PHRASES = (
    "percentage change", "percent change", "% change", "year-over-year",
    "year over year", "y/y", "yoy", "growth rate", "inflation rate",
    "annualized rate", "annualised rate", "per cent change",
)
#: Phrases naming a price or currency quantity, which look like a small bounded
#: number but should still be read as a level.
_LEVEL_PHRASES = ("exchange rate", "/cad", "/usd", "usdcad", "currency",
                  "dollars per", "price of", "per barrel", "dollars", "chained",
                  "constant prices", "millions", "thousands")
#: Weaker textual hints, used only when the data is inconclusive.
_RATE_WORDS = ("percent", "%", "yield", "rate", "ratio", "share")


def _percent_data_verdict(s: pd.Series) -> bool | None:
    """Judge from the values whether a series is already expressed in percent.

    Returns True, False, or None when the data alone cannot say.

    Metadata lies: Valet describes CPI-trim, which is published as a y/y rate,
    purely in terms of the price index it comes from, while StatCan stamps
    "seasonally adjusted at annual rates" onto dollar levels. The values
    themselves are honest — a rate sits in a narrow band near zero, an index or
    a dollar level is large and compounds upward.
    """
    x = s.dropna()
    if len(x) < 12:
        return None
    if (x <= 0).any():
        # Indices and dollar levels are strictly positive; a rate goes negative.
        return True
    mean_abs = float(x.abs().mean())
    if mean_abs >= 100:
        return False  # an index or a dollar level, whatever the text claims
    first = float(x.iloc[0])
    growth = float(x.iloc[-1]) / first if first != 0 else 1.0
    trend = abs(float(np.corrcoef(np.arange(len(x)), x.values)[0, 1]))
    if growth > 1.5 and trend > 0.8:
        return False  # compounds steadily upward, so it is a level
    if mean_abs < 30 and float(x.max() - x.min()) < 60:
        return True
    return None


def _looks_like_rate(hint: str, series: pd.Series | None = None) -> bool:
    """True when the series is already expressed in percent.

    Explicit wording wins, then the data, then weaker textual hints. The data
    outranks loose words because "at annual rates" and "Consumer Price Index"
    both appear on series that are the opposite of what they suggest.
    """
    h = (hint or "").lower()
    if any(p in h for p in _PERCENT_PHRASES):
        return True
    if series is not None:
        verdict = _percent_data_verdict(series)
        if verdict is True:
            # Text may veto only when it clearly names a price or currency pair.
            return not any(w in h for w in _LEVEL_PHRASES)
        if verdict is False:
            return False
    if any(w in h for w in _LEVEL_PHRASES):
        return False
    return any(w in h for w in _RATE_WORDS)


def choose_transform(panel: dict[str, pd.Series], integ: dict, seas: dict,
                     units_hint: str = "", units: str = "auto") -> dict:
    """Pick the transform the variable should enter the model as.

    Stationarity governs the choice, with two deliberate exceptions: a series
    that is already a rate stays in levels, and a strongly seasonal series is
    pushed to y/y, which differences the seasonal out rather than leaving a
    twelve-month cycle in the residuals.
    """
    order = integ.get("order", "")
    stationary_kinds = [
        k for k, r in integ.get("tests", {}).items()
        if r.get("verdict", "").startswith("stationary")
    ]
    if units == "percent":
        looks_like_rate = True
    elif units in ("index", "level", "price"):
        looks_like_rate = False
    else:
        looks_like_rate = _looks_like_rate(units_hint, panel.get("level"))
    strong_seasonal = seas.get("seasonal_strength", 0) >= 0.64

    if order == "I(0)" or "level" in stationary_kinds:
        choice, why = "level", "already stationary in levels"
    elif strong_seasonal and "yoy" in panel:
        choice, why = "yoy", "strong seasonality — y/y differences the seasonal out and matches how the Bank reports it"
    elif order == "I(1)":
        if looks_like_rate and "diff" in panel:
            choice, why = "diff", (
                "already expressed as a rate and I(1) in levels; the first difference "
                "is the change in percentage points, which is how the Bank discusses it"
            )
        elif "yoy" in panel and not looks_like_rate:
            choice, why = "yoy", "I(1) in levels; y/y is stationary and is the presentation convention"
        elif "log_diff" in panel:
            choice, why = "log_diff", "I(1) in levels; Δlog is stationary and reads as a growth rate"
        else:
            choice, why = "diff", "I(1) in levels; first difference is stationary"
    elif order.startswith("I(2)"):
        choice, why = ("diff2" if "diff2" in panel else "diff"), "level and first difference both look non-stationary"
    else:
        choice, why = ("yoy" if "yoy" in panel else "diff"), "stationarity tests inconclusive; defaulting to a growth rate"

    if choice not in panel:
        choice = "diff" if "diff" in panel else next(iter(panel))
        why += f" (fell back to {choice}: preferred transform undefined for this series)"

    return {
        "transform": choice,
        "label": TRANSFORM_LABELS.get(choice, choice),
        "reason": why,
        "stationary_transforms": stationary_kinds,
        "read_as": "percent" if looks_like_rate else "index or price level",
        "units_setting": units,
    }


def build_verdict(result: dict) -> dict:
    """The block that goes at the top of the report: keep it, drop it, or fix it."""
    flags, strengths = [], []
    cov = result["coverage"]
    freq = result["frequency"]

    if cov["years_of_history"] < 10:
        flags.append(f"only {cov['years_of_history']} years of history — thin for a 3-year projection")
    if cov["n_gaps"]:
        flags.append(f"{cov['n_gaps']} gap(s) in the series")
    if cov["staleness_periods"] > 3:
        flags.append(f"last observation is {cov['staleness_periods']} periods old — check if discontinued")
    if (cov.get("publication_lag_days") or 0) > 60:
        flags.append(f"publication lag of {cov['publication_lag_days']:.0f} days limits nowcasting use")
    if result["outliers"]["share_flagged"] > 0.02:
        flags.append(f"{result['outliers']['share_flagged']:.1%} of observations are outliers")

    breaks = result.get("structural_breaks", {})
    broken = [k for k, v in breaks.get("chow", {}).items() if v.get("break_at_5pct")]
    if broken:
        flags.append(f"structural break at {', '.join(broken)} — expect a Q&A question on this")

    keeps = []
    for key, rel in result.get("relationships", {}).items():
        xc = rel.get("cross_correlation", {})
        if "error" in xc:
            continue
        lead, corr = xc.get("peak_lead", 0), abs(xc.get("peak_corr", 0))
        oos_wins = [h for h, v in rel.get("oos", {}).items() if v.get("beats_benchmark")]
        if corr >= 0.3 and lead > 0:
            strengths.append(f"leads {rel['target']} by {lead} periods (|ρ|={corr:.2f})")
        if oos_wins:
            strengths.append(f"beats the AR benchmark for {rel['target']} at h={oos_wins}")
        if (corr >= 0.3 and lead > 0) or oos_wins or rel.get("granger", {}).get("causes_at_5pct"):
            keeps.append(rel["target"])

    red = result.get("redundancy", {})
    if red.get("applicable") and red.get("max_abs_corr", 0) > 0.9:
        flags.append(f"near-duplicate of {red['most_similar']} already on the shortlist")

    if keeps and not (red.get("max_abs_corr", 0) > 0.9):
        rec = f"KEEP — informative for: {', '.join(sorted(set(keeps)))}"
    elif keeps:
        rec = f"KEEP ONE — informative for {', '.join(sorted(set(keeps)))}, but overlaps the shortlist"
    else:
        rec = "WEAK — no lead, no Granger causality, and no out-of-sample gain against any target"

    return {
        "recommendation": rec,
        "recommended_transform": result["transform_choice"]["transform"],
        "recommended_transform_label": result["transform_choice"]["label"],
        "transform_reason": result["transform_choice"]["reason"],
        "integration_order": result["integration"]["order"],
        "seasonality": result["seasonality"].get("verdict", "not applicable"),
        "frequency": freq["label"],
        "strengths": strengths,
        "red_flags": flags,
    }


# ---------------------------------------------------------------------------
# Orchestration
# ---------------------------------------------------------------------------


def analyze(var: Variable, target_keys: list[str] | None = None,
            max_lag: int = 12, horizons: list[int] | None = None,
            shortlist: pd.DataFrame | None = None, units: str = "auto",
            verbose: bool = True) -> dict:
    """Run every block and return one nested result dictionary."""
    from . import targets as tg

    horizons = horizons or [1, 3, 6, 12]
    s = var.series.dropna().sort_index()
    s = s[~s.index.duplicated(keep="last")]
    if len(s) < 24:
        raise ValueError(f"{var.name}: need at least 24 observations, have {len(s)}")

    freq = infer_frequency(pd.DatetimeIndex(s.index))
    ppy = freq["periods_per_year"] or 12
    panel = transform_panel(s, ppy)

    result: dict = {
        "variable": {
            "name": var.name,
            "slug": var.slug,
            "source": var.source,
            "units": var.units,
            "description": var.description,
            "seasonal_adjustment": var.seasonal_adjustment,
        },
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "frequency": freq,
        "coverage": coverage(var, freq),
        "available_transforms": {k: TRANSFORM_LABELS[k] for k in panel},
    }

    _say(verbose, "  stationarity and integration order...")
    result["integration"] = integration_order(panel)
    _say(verbose, "  seasonality...")
    result["seasonality"] = seasonality(s, ppy)
    result["transform_choice"] = choose_transform(
        panel, result["integration"], result["seasonality"],
        f"{var.units} {var.description} {var.name}", units=units,
    )

    chosen = result["transform_choice"]["transform"]
    analysis_series = panel[chosen]
    result["analysis_series_name"] = chosen

    _say(verbose, "  descriptive statistics...")
    result["descriptives"] = {
        "level": describe_subsamples(s),
        chosen: describe_subsamples(analysis_series),
    }
    _say(verbose, "  persistence...")
    result["persistence"] = persistence(analysis_series, ppy)
    _say(verbose, "  outliers...")
    result["outliers"] = outliers(analysis_series)
    _say(verbose, "  structural breaks...")
    result["structural_breaks"] = structural_breaks(analysis_series, ppy)

    chosen_targets, skipped = tg.resolve(target_keys)
    result["targets_skipped"] = skipped
    for msg in skipped:
        _say(verbose, f"  note: {msg}")

    result["relationships"] = {}
    for t in chosen_targets:
        _say(verbose, f"  relationship vs {t.label}...")
        try:
            raw = t.fetch()
            t_freq = infer_frequency(pd.DatetimeIndex(raw.index))
            t_series = transform(raw, t.transform, t_freq["periods_per_year"] or 12).dropna()
            result["relationships"][t.key] = relate(
                analysis_series, t_series, t.label, max_lag, horizons
            )
            result["relationships"][t.key]["source"] = t.source
        except Exception as e:
            result["relationships"][t.key] = {"target": t.label, "error": str(e)}

    _say(verbose, "  redundancy vs shortlist...")
    result["redundancy"] = redundancy(analysis_series, shortlist, var.name)

    result["verdict"] = build_verdict(result)
    result["_panel"] = panel
    result["_series"] = s
    result["_analysis_series"] = analysis_series
    return result


def _say(verbose: bool, msg: str) -> None:
    if verbose:
        print(msg, flush=True)


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------


def make_figures(result: dict, outdir: Path) -> list[str]:
    """Write the diagnostic charts. Returns filenames relative to ``outdir``."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"figure.dpi": 130, "font.size": 9, "axes.grid": True,
                         "grid.alpha": 0.3, "axes.spines.top": False,
                         "axes.spines.right": False})
    figs: list[str] = []
    name = result["variable"]["name"]
    s = result["_series"]
    chosen = result["analysis_series_name"]
    a = result["_analysis_series"]

    # 1. Level and chosen transform
    fig, axes = plt.subplots(2, 1, figsize=(9, 6), sharex=True)
    axes[0].plot(s.index, s.values, lw=1.0, color="#1f4e79")
    axes[0].set_title(f"{name} — level")
    axes[1].plot(a.index, a.values, lw=1.0, color="#c0504d")
    axes[1].axhline(0, color="black", lw=0.6)
    axes[1].set_title(f"{TRANSFORM_LABELS.get(chosen, chosen)} (transform used for analysis)")
    for d in BREAK_DATES.values():
        for ax in axes:
            ax.axvline(pd.Timestamp(d), color="grey", ls=":", lw=0.8)
    fig.tight_layout()
    figs.append(_save(fig, outdir, "01_series.png"))

    # 2. Distribution
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.2))
    axes[0].hist(a.values, bins=40, color="#1f4e79", alpha=0.85)
    axes[0].set_title(f"Distribution — {chosen}")
    # Matplotlib 3.11 renamed the orientation argument; support both.
    horizontal = ({"orientation": "horizontal"}
                  if tuple(int(x) for x in matplotlib.__version__.split(".")[:2]) >= (3, 11)
                  else {"vert": False})
    axes[1].boxplot(a.values, widths=0.6, **horizontal)
    axes[1].set_title("Spread and outliers")
    fig.tight_layout()
    figs.append(_save(fig, outdir, "02_distribution.png"))

    # 3. ACF / PACF
    pers = result.get("persistence", {})
    if "acf" in pers:
        fig, axes = plt.subplots(1, 2, figsize=(9, 3.2))
        for ax, key, title in ((axes[0], "acf", "ACF"), (axes[1], "pacf", "PACF")):
            vals = pers[key]
            lo, hi = pers[f"{key}_lo"], pers[f"{key}_hi"]
            lags = np.arange(len(vals))
            ax.bar(lags, vals, width=0.4, color="#1f4e79")
            ax.fill_between(lags, np.array(lo) - np.array(vals),
                            np.array(hi) - np.array(vals), color="grey", alpha=0.2)
            ax.axhline(0, color="black", lw=0.6)
            ax.set_title(f"{title} — {chosen}")
            ax.set_xlabel("lag")
        fig.tight_layout()
        figs.append(_save(fig, outdir, "03_acf_pacf.png"))

    # 4. Rolling mean and standard deviation
    roll = result.get("structural_breaks", {}).get("rolling", {})
    if "_mean" in roll:
        fig, axes = plt.subplots(2, 1, figsize=(9, 5), sharex=True)
        axes[0].plot(roll["_mean"].index, roll["_mean"].values, color="#1f4e79")
        axes[0].set_title(f"Rolling mean ({roll['window_periods']} periods)")
        axes[1].plot(roll["_std"].index, roll["_std"].values, color="#c0504d")
        axes[1].set_title(f"Rolling standard deviation ({roll['window_periods']} periods)")
        for d in BREAK_DATES.values():
            for ax in axes:
                ax.axvline(pd.Timestamp(d), color="grey", ls=":", lw=0.8)
        fig.tight_layout()
        figs.append(_save(fig, outdir, "04_rolling_moments.png"))

    # 5. STL decomposition
    comp = result.get("seasonality", {}).get("_components")
    if comp:
        fig, axes = plt.subplots(3, 1, figsize=(9, 6), sharex=True)
        for ax, key, color in zip(axes, ("trend", "seasonal", "resid"),
                                  ("#1f4e79", "#4f8a3d", "#c0504d")):
            ax.plot(comp[key].index, comp[key].values, lw=0.9, color=color)
            ax.set_title(f"STL {key}")
        fig.tight_layout()
        figs.append(_save(fig, outdir, "05_stl.png"))

    # 6. Cross-correlograms against every target
    rels = {k: v for k, v in result.get("relationships", {}).items()
            if "profile" in v.get("cross_correlation", {})}
    if rels:
        n = len(rels)
        ncol = min(3, n)
        nrow = int(np.ceil(n / ncol))
        fig, axes = plt.subplots(nrow, ncol, figsize=(3.4 * ncol, 2.9 * nrow), squeeze=False)
        for ax, (key, rel) in zip(axes.flat, rels.items()):
            prof = rel["cross_correlation"]["profile"]
            leads = [d["lead"] for d in prof]
            corrs = [d["corr"] for d in prof]
            peak = rel["cross_correlation"]["peak_lead"]
            ax.bar(leads, corrs, width=0.7,
                   color=["#c0504d" if l == peak else "#1f4e79" for l in leads])
            ax.axhline(0, color="black", lw=0.6)
            ax.axvline(0, color="grey", ls=":", lw=0.8)
            ax.set_title(rel["target"], fontsize=8)
            ax.set_xlabel("variable leads →")
            ax.set_ylabel("correlation")
        for ax in axes.flat[len(rels):]:
            ax.axis("off")
        fig.suptitle("Cross-correlation: positive lead means the variable moves first", fontsize=9)
        fig.tight_layout()
        figs.append(_save(fig, outdir, "06_cross_correlation.png"))

    # 7. Rolling correlation stability
    stable = {k: v["rolling_correlation"] for k, v in result.get("relationships", {}).items()
              if "_series" in v.get("rolling_correlation", {})}
    if stable:
        fig, ax = plt.subplots(figsize=(9, 3.4))
        for key, rc in stable.items():
            label = result["relationships"][key]["target"]
            ax.plot(rc["_series"].index, rc["_series"].values, lw=1.0, label=label)
        ax.axhline(0, color="black", lw=0.6)
        ax.set_title("Rolling correlation with each target — is the relationship stable?")
        ax.legend(fontsize=7)
        fig.tight_layout()
        figs.append(_save(fig, outdir, "07_rolling_correlation.png"))

    # 8. Shortlist correlations
    red = result.get("redundancy", {})
    if red.get("applicable") and red.get("correlations"):
        corrs = red["correlations"]
        fig, ax = plt.subplots(figsize=(7, max(2.2, 0.35 * len(corrs) + 1)))
        labels = [c["variable"] for c in corrs]
        vals = [c["corr"] for c in corrs]
        ax.barh(labels, vals, color=["#c0504d" if abs(v) > 0.7 else "#1f4e79" for v in vals])
        ax.axvline(0, color="black", lw=0.6)
        for x in (-0.7, 0.7):
            ax.axvline(x, color="grey", ls=":", lw=0.8)
        ax.set_xlim(-1, 1)
        ax.set_title("Correlation with variables already on the shortlist")
        fig.tight_layout()
        figs.append(_save(fig, outdir, "08_shortlist_overlap.png"))

    return figs


def _save(fig, outdir: Path, filename: str) -> str:
    import matplotlib.pyplot as plt

    path = outdir / "figures" / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return f"figures/{filename}"


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------


def _fmt(v, nd: int = 3) -> str:
    if v is None:
        return "—"
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, float):
        return f"{v:,.{nd}f}"
    return str(v)


def _table(rows: list[list[str]], header: list[str]) -> str:
    out = ["| " + " | ".join(header) + " |",
           "|" + "|".join(["---"] * len(header)) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def write_report(result: dict, outdir: Path, figures: list[str]) -> Path:
    """Render the markdown report. The verdict block goes first, on purpose."""
    v = result["variable"]
    ver = result["verdict"]
    cov = result["coverage"]
    L: list[str] = []

    L.append(f"# EDA — {v['name']}\n")
    L.append(f"*Generated {result['generated_at']} · {v['source']}*\n")
    if v["description"]:
        L.append(f"> {v['description']}\n")

    # --- Verdict -----------------------------------------------------------
    L.append("## Verdict\n")
    L.append(f"**{ver['recommendation']}**\n")
    tc = result["transform_choice"]
    read_as = tc["read_as"] + (
        "" if tc["units_setting"] == "auto" else f" (forced by --units {tc['units_setting']})"
    )
    L.append(_table([
        ["Enter the model as", f"`{ver['recommended_transform']}` — {ver['recommended_transform_label']}"],
        ["Why", ver["transform_reason"]],
        ["Series read as", read_as],
        ["Order of integration", ver["integration_order"]],
        ["Seasonality", ver["seasonality"]],
        ["Frequency", ver["frequency"]],
        ["History", f"{cov['years_of_history']} years ({cov['start']} → {cov['end']}, n={cov['n_obs']})"],
    ], ["", ""]))
    L.append("")
    if ver["strengths"]:
        L.append("**Strengths**\n")
        L += [f"- {x}" for x in ver["strengths"]]
        L.append("")
    if ver["red_flags"]:
        L.append("**Red flags**\n")
        L += [f"- {x}" for x in ver["red_flags"]]
        L.append("")
    if result.get("targets_skipped"):
        L.append("**Targets skipped**\n")
        L += [f"- {x}" for x in result["targets_skipped"]]
        L.append("")

    # --- Coverage ----------------------------------------------------------
    L.append("## 1. Coverage, data quality and timeliness\n")
    L.append(_table([
        ["Observations", cov["n_obs"]],
        ["Span", f"{cov['start']} → {cov['end']}"],
        ["Frequency", f"{result['frequency']['label']} (median gap {_fmt(result['frequency']['median_days'], 1)} days)"],
        ["Missing periods", cov["missing_periods"]],
        ["Gaps", cov["n_gaps"]],
        ["Duplicate dates", cov["duplicate_dates"]],
        ["Longest flat run", cov["longest_flat_run"]],
        ["Last observation", f"{cov['last_observation']} ({_fmt(cov['staleness_periods'], 1)} periods ago)"],
        ["Publication lag", f"{_fmt(cov['publication_lag_days'], 0)} days" if cov["publication_lag_days"] else "—"],
    ], ["Measure", "Value"]))
    L.append("")
    if cov["gaps"]:
        L.append("Gaps found:\n")
        L.append(_table(
            [[g["after"], g["before"], f"{g['days']:.0f}", g["missing_periods"]] for g in cov["gaps"]],
            ["After", "Before", "Days", "Missing periods"],
        ))
        L.append("")

    # --- Transforms --------------------------------------------------------
    L.append("## 2. Transform choice\n")
    L.append(f"Transforms defined for this series: {', '.join(f'`{k}`' for k in result['available_transforms'])}.\n")
    L.append(f"Analysis below uses **`{result['analysis_series_name']}`** "
             f"({TRANSFORM_LABELS.get(result['analysis_series_name'])}).\n")

    # --- Stationarity ------------------------------------------------------
    L.append("## 3. Stationarity and order of integration\n")
    L.append(f"**{result['integration']['order']}** — {result['integration']['note']}\n")
    rows = []
    for kind, r in result["integration"]["tests"].items():
        if "error" in r:
            rows.append([f"`{kind}`", r["error"], "", "", ""])
            continue
        adf, kps = r.get("adf_c", {}), r.get("kpss_c", {})
        rows.append([
            f"`{kind}`",
            _fmt(adf.get("pvalue"), 4),
            _fmt(adf.get("rejects_unit_root_5pct")),
            _fmt(kps.get("pvalue"), 4),
            r.get("verdict", ""),
        ])
    L.append(_table(rows, ["Transform", "ADF p", "ADF rejects unit root", "KPSS p", "Verdict"]))
    L.append("\n*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*\n")

    # --- Seasonality -------------------------------------------------------
    L.append("## 4. Seasonality\n")
    seas = result["seasonality"]
    if not seas.get("applicable"):
        L.append(f"Not applicable — {seas.get('reason', '')}\n")
    else:
        L.append(_table([
            ["Seasonal strength", _fmt(seas.get("seasonal_strength"))],
            ["Trend strength", _fmt(seas.get("trend_strength"))],
            ["Seasonal dummy F-test p", _fmt(seas.get("seasonal_dummy_p"), 4)],
            ["Verdict", seas.get("verdict", "")],
        ], ["Measure", "Value"]))
        L.append("")

    # --- Persistence -------------------------------------------------------
    L.append("## 5. Persistence\n")
    pers = result["persistence"]
    L.append(_table([
        ["AR(1) coefficient", _fmt(pers.get("ar1"))],
        ["Shock half-life", f"{_fmt(pers.get('shock_half_life_periods'), 1)} periods"],
        ["Suggested AR lags (BIC)", _fmt(pers.get("suggested_ar_lags_bic"))],
        ["Ljung-Box p", _fmt(pers.get("ljung_box_p"), 4)],
        ["Serially correlated", _fmt(pers.get("serially_correlated_at_5pct"))],
    ], ["Measure", "Value"]))
    L.append("\n*The suggested lag order is a starting point for the VAR / ARIMA specification.*\n")

    # --- Descriptives ------------------------------------------------------
    L.append("## 6. Descriptive statistics\n")
    for series_key, blocks in result["descriptives"].items():
        L.append(f"### `{series_key}`\n")
        rows = []
        for window, d in blocks.items():
            if d.get("n", 0) < 8:
                rows.append([window, d.get("n", 0), "—", "—", "—", "—", "—", "—"])
                continue
            rows.append([window, d["n"], _fmt(d["mean"]), _fmt(d["std"]), _fmt(d["min"]),
                         _fmt(d["median"]), _fmt(d["max"]), _fmt(d["skew"], 2)])
        L.append(_table(rows, ["Window", "n", "Mean", "SD", "Min", "Median", "Max", "Skew"]))
        L.append("")
    L.append("*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*\n")

    # --- Outliers and breaks ----------------------------------------------
    L.append("## 7. Outliers and structural breaks\n")
    out = result["outliers"]
    L.append(f"{out['n_flagged']} observations ({out['share_flagged']:.2%}) exceed a robust "
             f"z-score of {out['threshold']} using {out['method']}.\n")
    if out["top"]:
        L.append(_table([[o["date"], _fmt(o["value"]), _fmt(o["robust_z"], 2)] for o in out["top"]],
                        ["Date", "Value", "Robust z"]))
        L.append("")
    br = result["structural_breaks"]
    if "cusum" in br and "pvalue" in br["cusum"]:
        L.append(f"CUSUM test on recursive residuals: p = {_fmt(br['cusum']['pvalue'], 4)} "
                 f"({'break detected' if br['cusum']['break_at_5pct'] else 'no break detected'}).\n")
    if br.get("chow"):
        rows = []
        for label, c in br["chow"].items():
            if "error" in c:
                rows.append([label, c["error"], "", ""])
            else:
                rows.append([label, _fmt(c["F"], 2), _fmt(c["pvalue"], 4), _fmt(c["break_at_5pct"])])
        L.append(_table(rows, ["Candidate break", "Chow F", "p", "Break at 5%"]))
        L.append(f"\n**{br.get('verdict', '')}**\n")

    # --- Relationships -----------------------------------------------------
    L.append("## 8. Relationship to the policy targets\n")
    L.append("Positive lead means the variable moves *before* the target, which is what "
             "makes it useful for forecasting rather than merely describing.\n")
    rows = []
    for key, rel in result.get("relationships", {}).items():
        if "error" in rel:
            rows.append([rel["target"], "—", "—", "—", "—", rel["error"]])
            continue
        xc = rel.get("cross_correlation", {})
        if "error" in xc:
            rows.append([rel["target"], "—", "—", "—", "—", xc["error"]])
            continue
        g = rel.get("granger", {})
        best_oos = min(
            (v for v in rel.get("oos", {}).values() if "rmse_ratio" in v),
            key=lambda d: d["rmse_ratio"], default=None,
        )
        rows.append([
            rel["target"],
            xc.get("peak_lead"),
            _fmt(xc.get("peak_corr")),
            _fmt(xc.get("contemporaneous_corr")),
            _fmt(g.get("best_pvalue"), 4) if "best_pvalue" in g else "—",
            f"{best_oos['rmse_ratio']} @ h={best_oos['horizon']}" if best_oos else "—",
        ])
    L.append(_table(rows, ["Target", "Peak lead", "Peak ρ", "Contemp. ρ", "Granger p", "Best OOS RMSE ratio"]))
    L.append("\n*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*\n")

    for key, rel in result.get("relationships", {}).items():
        if "error" in rel or "error" in rel.get("cross_correlation", {}):
            continue
        L.append(f"### {rel['target']}\n")
        L.append(f"{rel['summary']}\n")
        L.append(f"Source: {rel.get('source', '')} · aligned at {rel['aligned_frequency']} frequency · "
                 f"{rel['cross_correlation']['n_overlap']} overlapping observations "
                 f"({rel['cross_correlation']['overlap_start']} → {rel['cross_correlation']['overlap_end']}).\n")
        rows = []
        for h, pr in rel.get("predictive_regression", {}).items():
            oos = rel.get("oos", {}).get(h, {})
            if "error" in pr:
                rows.append([h, pr["error"], "", "", "", ""])
                continue
            rows.append([
                h, _fmt(pr["ar_benchmark_r2"]), _fmt(pr["with_variable_r2"]),
                _fmt(pr["incremental_r2"]), _fmt(pr["hac_tstat"], 2),
                _fmt(oos.get("rmse_ratio")) if "rmse_ratio" in oos else "—",
            ])
        L.append(_table(rows, ["Horizon", "AR R²", "AR + variable R²", "Incremental R²",
                               "HAC t", "OOS RMSE ratio"]))
        rc = rel.get("rolling_correlation", {})
        if "min" in rc:
            L.append(f"\nRolling {rc['window_years']}-year correlation ranges "
                     f"{rc['min']} to {rc['max']} (latest {rc['latest']}) — "
                     f"{'stable' if rc['stable'] else 'unstable'}.\n")
        L.append("")

    # --- Redundancy --------------------------------------------------------
    L.append("## 9. Redundancy against the shortlist\n")
    red = result.get("redundancy", {})
    if not red.get("applicable"):
        L.append(f"Not run — {red.get('reason', 'no shortlist supplied')}. "
                 "Pass `--shortlist` once the team has variables selected.\n")
    else:
        L.append(f"**{red['verdict']}**\n")
        L.append(_table([[c["variable"], _fmt(c["corr"]), c["n"]] for c in red["correlations"]],
                        ["Shortlist variable", "Correlation", "n"]))
        vif = red.get("vif", {})
        if "vif" in vif:
            L.append(f"\nVIF against the shortlist: **{vif['vif']}** "
                     f"(R² = {vif['r2_on_shortlist']}). {vif['note']}\n")

    # --- Figures -----------------------------------------------------------
    if figures:
        L.append("## 10. Figures\n")
        for f in figures:
            L.append(f"![{Path(f).stem}]({f})\n")

    path = outdir / "report.md"
    path.write_text("\n".join(L), encoding="utf-8")
    return path


def _jsonable(obj):
    """Strip the cached pandas objects and coerce numpy scalars for JSON."""
    if isinstance(obj, dict):
        return {k: _jsonable(v) for k, v in obj.items() if not str(k).startswith("_")}
    if isinstance(obj, (list, tuple)):
        return [_jsonable(v) for v in obj]
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating,)):
        f = float(obj)
        return f if np.isfinite(f) else None
    if isinstance(obj, (np.bool_,)):
        return bool(obj)
    if isinstance(obj, (pd.Series, pd.DataFrame, pd.Timestamp)):
        return None
    if isinstance(obj, float) and not np.isfinite(obj):
        return None
    return obj


def save(result: dict, outdir: str | Path, figures: bool = True) -> dict:
    """Write report.md, summary.json and the figures into ``outdir``."""
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    figs = make_figures(result, outdir) if figures else []
    report = write_report(result, outdir, figs)
    summary = outdir / "summary.json"
    summary.write_text(json.dumps(_jsonable(result), indent=2), encoding="utf-8")
    return {"report": report, "summary": summary, "figures": figs, "outdir": outdir}


# ---------------------------------------------------------------------------
# Command line
# ---------------------------------------------------------------------------


def _print_verdict(result: dict) -> None:
    ver = result["verdict"]
    cov = result["coverage"]
    line = "─" * 72
    print(f"\n{line}")
    print(f"  {result['variable']['name']}")
    print(line)
    print(f"  {ver['recommendation']}")
    print(f"  Enter as      : {ver['recommended_transform']} ({ver['recommended_transform_label']})")
    print(f"                  {ver['transform_reason']}")
    print(f"  Read as       : {result['transform_choice']['read_as']}")
    print(f"  Integration   : {ver['integration_order']}")
    print(f"  Seasonality   : {ver['seasonality']}")
    print(f"  History       : {cov['years_of_history']}y, {cov['n_obs']} obs, {ver['frequency']}")
    if ver["strengths"]:
        print("  Strengths     :")
        for x in ver["strengths"]:
            print(f"      + {x}")
    if ver["red_flags"]:
        print("  Red flags     :")
        for x in ver["red_flags"]:
            print(f"      ! {x}")
    print(line)


def build_parser():
    import argparse

    p = argparse.ArgumentParser(
        prog="python -m govchallenge.eda",
        description="Exploratory data analysis for one candidate macro variable.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""examples:
  python -m govchallenge.eda valet FXUSDCAD --start 2000-01-01
  python -m govchallenge.eda statcan v65201210 --targets cpi,rate
  python -m govchallenge.eda csv data/raw/x.csv --column starts --date-col REF_DATE
  python -m govchallenge.eda valet CPI_TRIM --shortlist shortlist.json
""",
    )
    sub = p.add_subparsers(dest="kind", required=False)

    v = sub.add_parser("valet", help="a Bank of Canada Valet series")
    v.add_argument("series_id")

    sc = sub.add_parser("statcan", help="a Statistics Canada vector, e.g. v65201210")
    sc.add_argument("vector")

    c = sub.add_parser("csv", help="a column of a local CSV")
    c.add_argument("path")
    c.add_argument("--column", required=True)
    c.add_argument("--date-col", default=None)

    for s in (v, sc, c):
        s.add_argument("--name", default=None, help="override the display name")
        s.add_argument("--start", default=None, help="earliest date to load (YYYY-MM-DD)")
        s.add_argument("--end", default=None, help="latest date to load (Valet only)")
        s.add_argument("--targets", default=None,
                       help="comma-separated target keys, or 'all' (default: cpi,cpi_trim,gdp_m,unemp,rate)")
        s.add_argument("--horizons", default="1,3,6,12",
                       help="forecast horizons in periods for the predictive regressions")
        s.add_argument("--max-lag", type=int, default=12,
                       help="maximum lead/lag for the cross-correlogram")
        s.add_argument("--units", choices=["auto", "percent", "index", "level", "price"],
                       default="auto",
                       help="override how the series is read: 'percent' if it is already "
                            "a rate (so it is differenced, not grown), 'index'/'level'/"
                            "'price' if it is a level (default: inferred from the data)")
        s.add_argument("--shortlist", default=None,
                       help="wide CSV or JSON spec list of variables already selected")
        s.add_argument("--out", default=None,
                       help="output directory (default: tests/eda/reports/<slug>)")
        s.add_argument("--no-figures", action="store_true", help="skip chart generation")
        s.add_argument("--quiet", action="store_true", help="suppress progress output")

    p.add_argument("--list-targets", action="store_true", help="list available targets and exit")
    return p


def main(argv: list[str] | None = None) -> int:
    from . import targets as tg

    parser = build_parser()
    args = parser.parse_args(argv)

    if getattr(args, "list_targets", False):
        have_key = tg.fred_key() is not None
        print(f"{'key':<12} {'source':<40} label")
        for k, t in tg.TARGETS.items():
            mark = "" if (not t.needs_fred or have_key) else "  [needs FRED_API_KEY, unset]"
            print(f"{k:<12} {t.source:<40} {t.label}{mark}")
        print(f"\ndefault: {','.join(tg.DEFAULT_TARGETS)}")
        if not have_key:
            print("FRED_API_KEY is not set; FRED targets will be skipped. "
                  "Get a free key at https://fredaccount.stlouisfed.org/apikeys")
        return 0

    if not args.kind:
        parser.print_help()
        return 1

    verbose = not args.quiet
    _say(verbose, f"Loading {args.kind}...")
    if args.kind == "valet":
        var = from_valet(args.series_id, start=args.start, end=args.end, name=args.name)
    elif args.kind == "statcan":
        var = from_statcan(args.vector, start=args.start, name=args.name)
    else:
        var = from_csv(args.path, args.column, args.date_col, name=args.name)
        if args.start:
            var.series = var.series.loc[pd.Timestamp(args.start):]

    shortlist = None
    if args.shortlist:
        _say(verbose, f"Loading shortlist from {args.shortlist}...")
        shortlist = load_shortlist(args.shortlist)

    target_keys = [t.strip() for t in args.targets.split(",")] if args.targets else None
    horizons = [int(h) for h in args.horizons.split(",") if h.strip()]

    _say(verbose, f"Analysing {var.name} ({len(var.series)} observations)...")
    result = analyze(var, target_keys=target_keys, max_lag=args.max_lag,
                     horizons=horizons, shortlist=shortlist, units=args.units,
                     verbose=verbose)

    outdir = Path(args.out) if args.out else REPO / "tests" / "eda" / "reports" / var.slug
    paths = save(result, outdir, figures=not args.no_figures)

    _print_verdict(result)
    print(f"\n  report  : {paths['report']}")
    print(f"  summary : {paths['summary']}")
    if paths["figures"]:
        print(f"  figures : {len(paths['figures'])} charts in {paths['outdir'] / 'figures'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
