"""Conditional forecasts and the checks run on them.

A scenario puts chosen variables on chosen paths. :func:`impose` finds the sequence of each
targeted variable's own structural shocks that does it and adds their effects to the model's
baseline forecast, as in ``notebooks/2026-10-11_sbvar_policy_paths.ipynb`` (Waggoner and Zha 1999;
Leeper and Zha 2003; Antolin-Diaz, Petrella and Rubio-Ramirez 2021). It works on any
:class:`models._r.RFitResult` with impulse responses, and imports no model.

    paths, shocks = scenarios.impose(res, baseline, {"GDP_GROWTH": target_path})
    dev = scenarios.deviation(paths, current_regime_paths)
    scenarios.stress_checks(dev, start=1)

Shocks are returned in standard deviations of the estimated shock: up to about two is a
"modest" intervention in Leeper and Zha's sense, one the estimated relationships can bear.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def impose(result, baseline: pd.DataFrame, targets: dict[str, np.ndarray]) -> tuple[pd.DataFrame, dict[str, np.ndarray]]:
    """Put each variable in ``targets`` on its path (NaN = leave free) using its own structural shock.

    Works forward one quarter at a time and, within a quarter, in structural order. The impact
    matrix is lower triangular, so a shock to a later variable never moves an earlier one on
    impact and the solution is exact. Uses median impulse responses.

    Returns the conditional forecast (same shape as ``baseline``) and, per targeted variable, the
    shocks needed in standard deviations.
    """
    horizon, cols = len(baseline), list(baseline.columns)
    order = [v for v in result.names if v in targets]
    unit, sd = {}, {}
    for v in order:
        irf = result.irf_to(v)["median"][cols].iloc[:horizon].to_numpy()
        sd[v] = irf[0, cols.index(v)]
        unit[v] = irf / sd[v]                       # response to a shock moving v by one unit on impact
    path = baseline.to_numpy(dtype=float).copy()
    eps = {v: np.zeros(horizon) for v in order}
    for t in range(horizon):
        for v in order:
            j = cols.index(v)
            if np.isnan(targets[v][t]):
                continue
            eps[v][t] = (targets[v][t] - path[t, j]) / unit[v][0, j]
            path[t:] += eps[v][t] * unit[v][: horizon - t]
    out = pd.DataFrame(path, index=baseline.index, columns=cols)
    for v in order:
        hit = ~np.isnan(targets[v])
        assert np.allclose(out[v].to_numpy()[hit], np.asarray(targets[v])[hit]), f"{v} missed its path"
    return out, {v: eps[v] / sd[v] for v in order}


def deviation(paths: pd.DataFrame, reference: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    """``paths`` minus ``reference`` for ``columns``, plus ``GDP_LEVEL``: the level of real GDP in %,
    cumulated from the q/q annualised growth deviation (each quarter adds growth / 4)."""
    d = paths[columns] - reference[columns]
    if "GDP_GROWTH" in d:
        d["GDP_LEVEL"] = d["GDP_GROWTH"].cumsum() / 4
    return d


def stress_checks(esc: pd.DataFrame, deesc: pd.DataFrame, start: int) -> dict:
    """The tariff workstream's stress test (its deck, slide 18) on an escalation deviation, plus
    two checks added here: unemployment falling in a trade war, and GDP falling when tariffs come
    down. A flag means the model's answer is not economically coherent, not that the code is wrong."""
    q = esc.index.to_period("Q").astype(str)
    cpi, gdp, u, r, fx = (esc[v] for v in ["CPI_TOTAL", "GDP_LEVEL", "UNEMP", "POLICY_RATE", "USDCAD"])
    flags = []
    if cpi.max() > 0.5 and gdp.min() > -0.25:
        flags.append("large inflation with little real damage")
    if gdp.min() >= 0:
        flags.append("no GDP deterioration")
    if u.iloc[start] > 0.3:
        flags.append("immediate unemployment jump")
    if u.min() < -0.1 and u.max() < 0.1:
        flags.append("unemployment falls")
    g_lo, g_hi = deesc["GDP_LEVEL"].min(), deesc["GDP_LEVEL"].max()
    if g_lo < -0.25 and abs(g_lo) > g_hi:
        flags.append("de-escalation lowers GDP")
    return {
        "CPI peak, pp": cpi.max(), "CPI peak quarter": q[cpi.argmax()], "CPI 2028Q4, pp": cpi.iloc[-1],
        "GDP level trough, %": gdp.min(), "GDP trough quarter": q[gdp.argmin()],
        "unemployment high, pp": u.max(), "unemployment low, pp": u.min(),
        "policy rate high, pp": r.max(), "policy rate low, pp": r.min(),
        "USD/CAD after 4 quarters, %": fx.iloc[start + 3],
        "de-escalation: GDP level low, %": g_lo, "de-escalation: GDP level high, %": g_hi,
        "red flags": "; ".join(flags) or "none",
    }


def weighted(deesc: pd.DataFrame, esc: pd.DataFrame, w_deesc: float, w_esc: float, period: str = "2027") -> pd.Series:
    """Weighted average deviation over ``period``; the current regime takes the remaining weight and
    contributes zero, since deviations are measured from it. Weights are a sensitivity exercise,
    not probabilities."""
    return w_deesc * deesc.loc[period].mean() + w_esc * esc.loc[period].mean()


def break_even(deesc: pd.DataFrame, esc: pd.DataFrame, w_deesc: float, variable: str = "POLICY_RATE",
               threshold: float = 0.25, step: float = 0.05, period: str = "2027") -> str:
    """Smallest escalation weight (on a grid of ``step``) at which the weighted ``period``-average
    deviation of ``variable`` reaches ``threshold`` in absolute value, with its direction."""
    for w in np.round(np.arange(0, 1 - w_deesc + 1e-9, step), 2):
        x = weighted(deesc, esc, w_deesc, w, period)[variable]
        if abs(x) >= threshold:
            return f"{w:.0%} ({'up' if x > 0 else 'down'})"
    return "never"
