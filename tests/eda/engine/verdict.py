"""Which form the variable should enter the model in, and whether to keep it.

These are the judgement calls. Everything else in the screener computes
numbers; this module turns them into a recommendation, so the reasoning is
written out in prose next to each rule.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .config import (
    LEAD_CORR,
    MARGINAL_RMSE_RATIO,
    NEAR_DUPLICATE_CORR,
    OUTLIER_SHARE_FLAG,
    PUBLICATION_LAG_DAYS,
    STALE_PERIODS,
    STRONG_SEASONAL,
    THIN_HISTORY_YEARS,
)
from .series import TRANSFORM_LABELS, periods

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
    strong_seasonal = seas.get("seasonal_strength", 0) >= STRONG_SEASONAL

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

    if cov["years_of_history"] < THIN_HISTORY_YEARS:
        flags.append(f"only {cov['years_of_history']} years of history — thin for a 3-year projection")
    if cov["n_gaps"]:
        flags.append(f"{cov['n_gaps']} gap(s) in the series")
    if cov["staleness_periods"] > STALE_PERIODS:
        flags.append(f"last observation is {cov['staleness_periods']} periods old — check if discontinued")
    if (cov.get("publication_lag_days") or 0) > PUBLICATION_LAG_DAYS:
        flags.append(f"publication lag of {cov['publication_lag_days']:.0f} days limits nowcasting use")
    if result["outliers"]["share_flagged"] > OUTLIER_SHARE_FLAG:
        flags.append(f"{result['outliers']['share_flagged']:.1%} of observations are outliers")

    breaks = result.get("structural_breaks", {})
    broken = [k for k, v in breaks.get("chow", {}).items() if v.get("break_at_5pct")]
    if broken:
        flags.append(f"structural break at {', '.join(broken)} — expect a Q&A question on this")

    keeps = []
    gate_rows = []
    for key, rel in result.get("relationships", {}).items():
        xc = rel.get("cross_correlation", {})
        if "error" in xc:
            gate_rows.append({
                "target": rel.get("target", key),
                "evaluated": False,
                "note": xc.get("error", "not evaluated"),
                "passed": False,
            })
            continue
        lead, corr = xc.get("peak_lead", 0), abs(xc.get("peak_corr", 0))
        oos_wins = [h for h, v in rel.get("oos", {}).items() if v.get("beats_benchmark")]
        granger = rel.get("granger", {})

        lead_test = bool(corr >= LEAD_CORR and lead > 0)
        oos_test = bool(oos_wins)
        granger_test = bool(granger.get("causes_at_5pct"))

        if lead_test:
            strengths.append(f"leads {rel['target']} by {lead} periods (|ρ|={corr:.2f})")
        if oos_test:
            strengths.append(f"beats the AR benchmark for {rel['target']} at h={sorted(oos_wins)}")

        passed = lead_test or oos_test or granger_test
        if passed:
            keeps.append(rel["target"])

        ratios = [v["rmse_ratio"] for v in rel.get("oos", {}).values() if "rmse_ratio" in v]
        best_ratio = min(ratios) if ratios else None
        # Clear evidence is a lead, or an out-of-sample gain of 2% or more. A pass
        # carried only by Granger or a sliver of RMSE is marginal.
        clear = lead_test or (oos_test and best_ratio is not None and best_ratio < MARGINAL_RMSE_RATIO)
        gate_rows.append({
            "target": rel["target"],
            "evaluated": True,
            "frequency": rel.get("aligned_frequency", ""),
            "peak_lead": lead,
            "peak_corr": xc.get("peak_corr"),
            "lead_test": lead_test,
            "oos_win_horizons": sorted(oos_wins),
            "best_rmse_ratio": best_ratio,
            "oos_test": oos_test,
            "granger_pvalue": granger.get("best_pvalue"),
            "granger_lag": granger.get("best_lag"),
            "granger_test": granger_test,
            "passed": passed,
            "marginal": bool(passed and not clear),
        })

    red = result.get("redundancy", {})
    max_overlap = red.get("max_abs_corr", 0) if red.get("applicable") else 0
    if max_overlap > NEAR_DUPLICATE_CORR:
        flags.append(f"near-duplicate of {red['most_similar']} already on the shortlist")

    if keeps and not (max_overlap > NEAR_DUPLICATE_CORR):
        rec = f"KEEP — informative for: {', '.join(sorted(set(keeps)))}"
    elif keeps:
        rec = f"KEEP ONE — informative for {', '.join(sorted(set(keeps)))}, but overlaps the shortlist"
    else:
        rec = "WEAK — no lead, no Granger causality, and no out-of-sample gain against any target"

    reason = _verdict_reason(gate_rows, bool(keeps) and max_overlap > NEAR_DUPLICATE_CORR, red)
    meaning = VERDICT_MEANING[rec.split(" —")[0]]
    strength = _strength(gate_rows)

    gate = {
        "rule": (
            "A variable passes for a target when ANY of the three tests below holds. "
            "Passing at least one target gives KEEP, passing none gives WEAK, and a "
            f"correlation above {NEAR_DUPLICATE_CORR} with something already on the "
            "shortlist downgrades KEEP to KEEP ONE."
        ),
        "tests": [
            {
                "name": "Leads the target",
                "criterion": f"peak |correlation| >= {LEAD_CORR} at a positive lead",
                "threshold": LEAD_CORR,
                "set_in": "config.LEAD_CORR",
            },
            {
                "name": "Beats the AR benchmark",
                "criterion": "out-of-sample RMSE ratio < 1.0 at one or more horizons",
                "threshold": 1.0,
                "set_in": "relationships.oos_gain (fixed at 1.0)",
            },
            {
                "name": "Granger causality",
                "criterion": "lowest p-value across the tested lags < 0.05",
                "threshold": 0.05,
                "set_in": "relationships.granger (fixed at 0.05)",
            },
        ],
        "per_target": gate_rows,
        "n_targets_evaluated": sum(1 for r in gate_rows if r.get("evaluated")),
        "n_targets_passed": len(set(keeps)),
        "redundancy_downgrade": bool(keeps) and max_overlap > NEAR_DUPLICATE_CORR,
        "caveats": [
            "The three tests are combined with OR, so any one of them alone carries a pass. "
            "The gate is tuned to avoid discarding a useful variable, so it is permissive.",
            "Granger causality takes the lowest p-value across every tested lag and compares "
            "it to 0.05, which inflates the false-positive rate well above 5%. Treat it as "
            "the weakest of the three tests.",
            "Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of "
            "significance, so an improvement of a fraction of a percent counts as a win.",
            f"A pass is marked marginal when it rests only on Granger or on an RMSE gain under "
            f"{(1 - MARGINAL_RMSE_RATIO) * 100:.0f}%, with no lead. The label is for reading the "
            "result; it does not change the recommendation.",
            "Red flags are advisory. They never change the recommendation.",
        ],
    }

    return {
        "recommendation": rec,
        "meaning": meaning,
        "strength": strength,
        "reason": reason,
        "gate": gate,
        "recommended_transform": result["transform_choice"]["transform"],
        "recommended_transform_label": result["transform_choice"]["label"],
        "transform_reason": result["transform_choice"]["reason"],
        "integration_order": result["integration"]["order"],
        "seasonality": result["seasonality"].get("verdict", "not applicable"),
        "frequency": freq["label"],
        "strengths": strengths,
        "red_flags": flags,
    }


#: What each recommendation does and does not claim. The gate is permissive on
#: purpose, so a KEEP is the screen declining to rule a variable out, not a
#: finding that it belongs in the model. Printed under every verdict so nobody
#: reads more into the word than the tests support.
VERDICT_MEANING = {
    "KEEP": (
        "the variable is not obviously useless. It passed at least one of three "
        "permissive tests for at least one target. It does NOT mean the variable "
        "belongs in the model; that is decided by backtesting it against the shortlist."
    ),
    "KEEP ONE": (
        "the variable is not obviously useless, but it largely duplicates something "
        "already on the shortlist, so keep at most one of the two. Like KEEP, it does "
        "NOT mean the variable belongs in the model; backtesting decides that."
    ),
    "WEAK": (
        "the variable failed all three tests for every target. Because the tests are "
        "permissive, this is strong evidence it adds no forecasting value; include it "
        "only on a clear economic argument."
    ),
}


def _strength(rows: list[dict]) -> str:
    """Count clear passes, marginal passes and fails, naming the targets in each."""
    evaluated = [r for r in rows if r.get("evaluated")]
    groups = [
        ("clear pass", "clear passes", [r for r in evaluated if r["passed"] and not r["marginal"]]),
        ("marginal pass", "marginal passes", [r for r in evaluated if r["marginal"]]),
        ("fail", "fails", [r for r in evaluated if not r["passed"]]),
    ]
    parts = [f"{len(g)} {one if len(g) == 1 else many} ({'; '.join(r['target'] for r in g)})"
             for one, many, g in groups if g]
    if not parts:
        return "no target could be evaluated."
    out = ", ".join(parts) + "."
    if evaluated and not groups[0][2] and groups[1][2]:
        out += " Every pass is marginal, so this is the weakest kind of KEEP."
    return out


def _evidence(row: dict) -> list[str]:
    """The tests a target passed, each with the number that passed it."""
    out = []
    if row["lead_test"]:
        out.append(f"leads it by {periods(row['peak_lead'], row['frequency'])} with "
                   f"|ρ| = {abs(row['peak_corr']):.2f}, above the {LEAD_CORR} floor")
    if row["oos_test"]:
        r = row["best_rmse_ratio"]
        out.append(f"beats the AR benchmark out of sample at h={row['oos_win_horizons']} "
                   f"(best RMSE ratio {r:.3f}, a {(1 - r) * 100:.1f}% gain)")
    if row["granger_test"]:
        out.append(f"Granger-causes it (p = {row['granger_pvalue']:.4f} at lag {row['granger_lag']})")
    return out


def _marginal_basis(row: dict) -> str:
    bits = []
    if row["granger_test"]:
        bits.append("Granger")
    if row["oos_test"]:
        bits.append(f"an RMSE gain under {(1 - MARGINAL_RMSE_RATIO) * 100:.0f}%")
    return " and ".join(bits) or "no clear test"


def _verdict_reason(rows: list[dict], downgraded: bool, red: dict) -> str:
    """One paragraph: which test decided the call, against which target, and how close it was."""
    evaluated = [r for r in rows if r.get("evaluated")]
    if not evaluated:
        return "No target could be evaluated, so there is no evidence either way."
    passed = [r for r in evaluated if r["passed"]]
    clear = [r for r in passed if not r["marginal"]]
    marginal = [r for r in passed if r["marginal"]]
    failed = [r for r in evaluated if not r["passed"]]

    if not passed:
        closest = max(evaluated, key=lambda r: abs(r.get("peak_corr") or 0))
        ratio = closest.get("best_rmse_ratio")
        gp = closest.get("granger_pvalue")
        return (
            f"Fails all three tests for every one of the {len(evaluated)} target(s) evaluated. "
            f"Closest call: {closest['target']} (peak |ρ| = {abs(closest.get('peak_corr') or 0):.2f} "
            f"at lead {closest.get('peak_lead')}, best RMSE ratio "
            f"{'—' if ratio is None else f'{ratio:.3f}'}, Granger p = {'—' if gp is None else f'{gp:.4f}'})."
        )

    parts = [f"Passes for {len(passed)} of {len(evaluated)} target(s)."]
    if clear:
        best = min(clear, key=lambda r: (not r["lead_test"], r.get("best_rmse_ratio") or 1.0))
        parts.append(f"Strongest evidence is for {best['target']}: it {'; it '.join(_evidence(best))}.")
        others = [r["target"] for r in clear if r is not best]
        if others:
            parts.append(f"Also a clear pass for {'; '.join(others)}.")
    for r in marginal:
        parts.append(f"Marginal for {r['target']}: the pass rests only on {_marginal_basis(r)}, "
                     "so it would not survive a stricter gate.")
    if failed:
        parts.append(f"Fails all three tests for {'; '.join(r['target'] for r in failed)}.")
    if not clear:
        parts.append("Every pass is marginal, so treat this KEEP as provisional.")
    if downgraded:
        parts.append(f"Downgraded to KEEP ONE: its correlation with {red['most_similar']} on the "
                     f"shortlist ({red['max_abs_corr']:.2f}) is above {NEAR_DUPLICATE_CORR}.")
    return " ".join(parts)
