"""The economic reading: what the variable is, and what its numbers mean.

Two halves. The notes in ``variable_notes.toml`` are written by the team and
say what a series measures, the channel it works through, and the sign theory
expects against each target. The sentences here are fixed templates that read
the screener's numbers against those notes. Nothing is generated, so a run is
as deterministic as the rest of the screener, and a series with no note is
reported as having none rather than given a made-up story.
"""

from __future__ import annotations

import tomllib
from pathlib import Path

from .config import (
    FAST_HALF_LIFE_YEARS,
    LEAD_CORR,
    OVERLAP_CORR,
    SIGN_PVALUE,
    SLOW_HALF_LIFE_YEARS,
)
from .series import TRANSFORM_LABELS, periods

NOTES_PATH = Path(__file__).resolve().parents[1] / "variable_notes.toml"

SIGN_CONVENTION = (
    "Signs come from the predictive regression: the coefficient on the variable when "
    "the target h periods ahead is regressed on the variable and the target's own current "
    "value, at the horizon where it is most significant. \"Expected\" is the sign the "
    "notes file says theory predicts for a rise in the variable."
)


# ---------------------------------------------------------------------------
# Notes
# ---------------------------------------------------------------------------


def load_notes(path: str | Path | None = None) -> dict:
    """Read the notes file into ``{lower-case id: entry}``, aliases included."""
    path = Path(path) if path else NOTES_PATH
    if not path.exists():
        return {}
    with path.open("rb") as f:
        raw = tomllib.load(f)
    out = {}
    for key, entry in raw.items():
        entry = {**entry, "key": key}
        for k in [key, *entry.get("aliases", [])]:
            out[str(k).lower()] = entry
    return out


def note_for(series_id: str, notes: dict) -> dict | None:
    return notes.get((series_id or "").lower())


# ---------------------------------------------------------------------------
# Reading the results
# ---------------------------------------------------------------------------


def economic_reading(result: dict, series_id: str, notes: dict | None = None) -> dict:
    """Sentences, per target and for the variable as a whole, that say what the numbers mean."""
    notes = load_notes() if notes is None else notes
    note = note_for(series_id, notes)
    expected = (note or {}).get("targets", {})

    per_target = []
    for key, rel in result.get("relationships", {}).items():
        if "error" in rel or "error" in rel.get("cross_correlation", {}):
            continue
        sign = _sign_reading(rel, expected.get(key))
        sentences = [sign["sentence"], _timing_sentence(rel), _stability_sentence(rel)]
        per_target.append({
            "key": key,
            "target": rel["target"],
            **{k: v for k, v in sign.items() if k != "sentence"},
            "sentences": [s for s in sentences if s],
        })

    return {
        "series_id": series_id,
        "note": note,
        "notes_file": "tests/eda/variable_notes.toml",
        "sign_convention": SIGN_CONVENTION,
        "per_target": per_target,
        "diagnostics": [s for s in (
            _persistence_sentence(result),
            _break_sentence(result),
            _redundancy_sentence(result),
        ) if s],
    }


def _sign_reading(rel: dict, exp: dict | None) -> dict:
    """Compare the observed sign of the predictive coefficient with the one theory expects."""
    freq = rel.get("aligned_frequency", "")
    fits = [(int(h), pr) for h, pr in rel.get("predictive_regression", {}).items()
            if "hac_pvalue" in pr]
    exp_sign = (exp or {}).get("sign")
    why = (exp or {}).get("why", "")
    if not fits:
        return {"check": "not estimated", "expected_sign": exp_sign, "observed_sign": None,
                "sentence": "The predictive regression could not be estimated, so there is no sign to read."}

    h, pr = min(fits, key=lambda x: (x[1]["hac_pvalue"], x[0]))
    observed = "+" if pr["coef"] > 0 else "-"
    significant = pr["hac_pvalue"] < SIGN_PVALUE
    base = {"expected_sign": exp_sign, "observed_sign": observed, "horizon": h,
            "coef": pr["coef"], "hac_pvalue": pr["hac_pvalue"]}

    if not significant:
        s = (f"No horizon gives a significant sign (best HAC p = {pr['hac_pvalue']:.3f} at "
             f"h={h}), so the data say nothing reliable about direction.")
        if exp_sign in ("+", "-"):
            s += f" Theory expects {_word(exp_sign)}: {why}."
        return {**base, "check": "insignificant", "sentence": s}

    fact = (f"A rise in the variable is followed by a {'higher' if observed == '+' else 'lower'} "
            f"target {periods(h, freq)} later (HAC t = {pr['hac_tstat']:.2f}, p = {pr['hac_pvalue']:.3f})")
    if exp_sign is None:
        return {**base, "check": "no expectation", "sentence":
                f"{fact}. There is no expected sign on file for this target; add one to the notes file."}
    if exp_sign == "?":
        return {**base, "check": "ambiguous", "sentence":
                f"{fact}. Theory is ambiguous here: {why}. The data side with the "
                f"{'positive' if observed == '+' else 'negative'} channel over this sample."}
    if observed == exp_sign:
        return {**base, "check": "matches", "sentence":
                f"{fact}, which is the sign theory expects: {why}."}

    s = (f"{fact}. **Counter-intuitive:** theory expects {_word(exp_sign)} ({why}).")
    if exp.get("puzzle"):
        s += f" The usual explanation: {exp['puzzle']}."
    else:
        s += (" Check for a common driver or the policy reaction function before relying on it.")
    s += " Expect a Q&A question on this."
    return {**base, "check": "contradicts", "sentence": s}


def _word(sign: str) -> str:
    return "a positive sign" if sign == "+" else "a negative sign"


def _timing_sentence(rel: dict) -> str:
    xc = rel["cross_correlation"]
    freq = rel.get("aligned_frequency", "")
    lead, corr = xc.get("peak_lead", 0), xc.get("peak_corr", 0)
    if lead > 0:
        s = f"The correlation peaks with the variable {periods(lead, freq)} ahead (ρ = {corr:.2f})"
        return s + (", so it moves early enough to help a forecast." if abs(corr) >= LEAD_CORR
                    else f", but at |ρ| below {LEAD_CORR} the lead is too weak to lean on.")
    if lead < 0:
        return (f"The correlation peaks with the target {periods(-lead, freq)} ahead "
                f"(ρ = {corr:.2f}): the variable mostly follows the target rather than predicting it.")
    return (f"The correlation peaks in the same period (ρ = {corr:.2f}): the variable moves "
            "with the target, which helps nowcast it more than forecast it.")


def _stability_sentence(rel: dict) -> str:
    rc = rel.get("rolling_correlation", {})
    if "min" not in rc:
        return ""
    span = f"between {rc['min']} and {rc['max']} (latest {rc['latest']})"
    if rc["stable"]:
        return f"The {rc['window_years']}-year rolling correlation stays {span}, so the relationship has held across regimes."
    if rc["min"] * rc["max"] < 0:
        return (f"The {rc['window_years']}-year rolling correlation swings {span} and changes sign: "
                "the relationship depends on the regime, so say which regime the projection assumes.")
    return (f"The {rc['window_years']}-year rolling correlation moves {span} without changing sign: "
            "the direction is stable, the strength is not.")


def _persistence_sentence(result: dict) -> str:
    hl = result.get("persistence", {}).get("shock_half_life_periods")
    if hl is None:
        return ""
    freq = result["frequency"]
    ppy = freq.get("periods_per_year") or 12
    years = hl / ppy
    form = TRANSFORM_LABELS.get(result["analysis_series_name"], result["analysis_series_name"])
    head = f"In the form it enters the model ({form}), a shock fades by half in {periods(hl, freq['label'])}"
    if years < FAST_HALF_LIFE_YEARS:
        return (f"{head}. That is fast: period-to-period moves are mostly noise, and the "
                "information is in the cumulated change, not the latest print.")
    if years >= SLOW_HALF_LIFE_YEARS:
        return (f"{head} (about {years:.1f} years). That is slow-moving: a shock today still "
                "matters well into a 3-year projection, and a VAR will need enough lags to carry it.")
    return f"{head}. Shocks are moderately persistent and play out within about a year."


def _break_sentence(result: dict) -> str:
    chow = result.get("structural_breaks", {}).get("chow", {})
    broken = [k for k, v in chow.items() if v.get("break_at_5pct")]
    if not broken:
        return ""
    return (f"Its dynamics shift at {', '.join(broken)} (Chow test, 5%). Evidence from before "
            "the break may not describe today's economy, so lean on the post-break sample "
            "when defending the relationship.")


def _redundancy_sentence(result: dict) -> str:
    red = result.get("redundancy", {})
    if not red.get("applicable"):
        return ""
    if red["max_abs_corr"] > OVERLAP_CORR:
        return (f"It shares most of its variation with {red['most_similar']} on the shortlist "
                f"(|ρ| = {red['max_abs_corr']:.2f}). Keeping both needs an argument that they "
                "carry different economic channels.")
    return "It adds variation the shortlist does not already carry."
