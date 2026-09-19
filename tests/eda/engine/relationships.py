"""How a candidate relates to a policy target, and to the shortlist.

The target battery (lead/lag, Granger, rolling correlation, predictive
regression, out-of-sample gain) runs on two series already aligned to the
same frequency. Redundancy compares the candidate against every variable the
team has already picked.
"""

from __future__ import annotations

import contextlib
import io
import warnings

import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.tsa.stattools import grangercausalitytests

from .config import NEAR_DUPLICATE_CORR, OVERLAP_CORR, VIF_CONCERN
from .series import align_frequency

# ---------------------------------------------------------------------------
# Relationship to one policy target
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
# Redundancy against the existing shortlist
# ---------------------------------------------------------------------------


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
    if abs(worst["corr"]) > NEAR_DUPLICATE_CORR:
        verdict = f"near-duplicate of {worst['variable']} (ρ={worst['corr']}) — including both adds little"
    elif abs(worst["corr"]) > OVERLAP_CORR:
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
            "concerning": bool(v > VIF_CONCERN),
            "note": "VIF > 5 means the shortlist already explains most of this variable.",
        }
    except Exception as e:
        return {"error": str(e)}
