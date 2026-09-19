"""Single-series diagnostics: coverage, moments, stationarity, seasonality,
persistence, outliers and structural breaks.

Every function takes a series (and sometimes the periods per year) and returns
a plain dict. Anything that fails is reported inside the dict rather than
raised, so one broken test never takes the whole report down.
"""

from __future__ import annotations

import warnings
from datetime import datetime

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats as sps
from statsmodels.stats.diagnostic import acorr_ljungbox, breaks_cusumolsresid
from statsmodels.tsa.ar_model import ar_select_order
from statsmodels.tsa.seasonal import STL
from statsmodels.tsa.stattools import acf, adfuller, kpss, pacf

from .config import BREAK_DATES, MODERATE_SEASONAL, OUTLIER_Z, STRONG_SEASONAL, SUBSAMPLES
from .variable import Variable

# ---------------------------------------------------------------------------
# Coverage, data quality, timeliness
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
    expected = _expected_periods(idx, freq, median_days)

    return {
        "n_obs": int(len(s)),
        "start": str(idx[0].date()),
        "end": str(idx[-1].date()),
        "years_of_history": round(float((idx[-1] - idx[0]).days) / 365.25, 1),
        "expected_periods": expected,
        "missing_periods": max(0, expected - len(s)),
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
# Descriptive statistics
# ---------------------------------------------------------------------------


def describe(s: pd.Series) -> dict:
    """Moments plus a normality test, for one series."""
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
# Stationarity and order of integration
# ---------------------------------------------------------------------------


def stationarity(s: pd.Series) -> dict:
    """ADF and KPSS, each in constant-only and constant-plus-trend form.

    They test opposite nulls, so agreement is what makes the call trustworthy:
    ADF rejects *and* KPSS fails to reject means stationary.
    """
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
# Seasonality
# ---------------------------------------------------------------------------


def seasonality(s: pd.Series, ppy: int) -> dict:
    """STL seasonal strength plus a seasonal-dummy F-test."""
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
    if strength >= STRONG_SEASONAL:
        out["verdict"] = "strong seasonality — use the SA vintage, deseasonalise, or work in y/y terms"
    elif strength >= MODERATE_SEASONAL:
        out["verdict"] = "moderate seasonality — check whether the source is already SA"
    else:
        out["verdict"] = "little seasonality — series looks seasonally adjusted or naturally smooth"
    return out


def _seasonal_dummy_test(x: pd.Series, ppy: int) -> dict:
    """F-test on period-of-year dummies, run on the differenced series."""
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
# Persistence
# ---------------------------------------------------------------------------


def persistence(s: pd.Series, ppy: int) -> dict:
    """ACF/PACF, AR(1) persistence, shock half-life, and a suggested lag order."""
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
# Outliers and structural breaks
# ---------------------------------------------------------------------------


def outliers(s: pd.Series, threshold: float = OUTLIER_Z) -> dict:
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
