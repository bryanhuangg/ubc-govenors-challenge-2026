"""Render a result dict as report.md and summary.json."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from .figures import make_figures
from .series import TRANSFORM_LABELS


def _fmt(v, nd: int = 3) -> str:
    if v is None:
        return "—"
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, float):
        return f"{v:,.{nd}f}"
    return str(v)


def _cell(value) -> str:
    """Escape pipes so a value like "peak |correlation|" cannot split the row."""
    return str(value).replace("|", "\\|")


def _table(rows: list[list[str]], header: list[str]) -> str:
    out = ["| " + " | ".join(_cell(h) for h in header) + " |",
           "|" + "|".join(["---"] * len(header)) + "|"]
    out += ["| " + " | ".join(_cell(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def _gate_section(gate: dict) -> list[str]:
    """Spell out the rule the recommendation came from, and the evidence per target.

    The recommendation is one word; on its own it hides which of three tests
    fired, which target it fired against, and how close the call was. Anyone
    presenting this needs to answer that, so the whole gate is written out.
    """
    if not gate:
        return []

    L = ["### How this verdict was reached\n", f"{gate['rule']}\n"]

    L.append(_table(
        [[t["name"], t["criterion"], t["set_in"]] for t in gate.get("tests", [])],
        ["Test", "Passes when", "Threshold set in"],
    ))
    L.append("")

    rows = []
    for r in gate.get("per_target", []):
        if not r.get("evaluated"):
            rows.append([r["target"], "—", "—", "—", f"not evaluated ({r.get('note', '')})"])
            continue
        lead = (f"{_mark(r['lead_test'])} ρ={_fmt(r['peak_corr'], 2)} "
                f"at lead {r['peak_lead']}")
        oos = _mark(r["oos_test"])
        if r["best_rmse_ratio"] is not None:
            oos += f" best ratio {_fmt(r['best_rmse_ratio'], 3)}"
            if r["oos_win_horizons"]:
                oos += f" (h={r['oos_win_horizons']})"
        gr = _mark(r["granger_test"])
        if r["granger_pvalue"] is not None:
            gr += f" p={_fmt(r['granger_pvalue'], 4)} at lag {r['granger_lag']}"
        result = "fail"
        if r["passed"]:
            result = "PASS (marginal)" if r.get("marginal") else "**PASS**"
        rows.append([r["target"], lead, oos, gr, result])

    L.append(_table(rows, ["Target", "Leads", "Beats AR benchmark",
                           "Granger", "Result"]))
    L.append("")

    passed = gate.get("n_targets_passed", 0)
    evaluated = gate.get("n_targets_evaluated", 0)
    line = f"Passed {passed} of {evaluated} target(s) evaluated."
    if gate.get("redundancy_downgrade"):
        line += " Downgraded to KEEP ONE by the shortlist overlap above."
    L.append(f"{line}\n")

    if gate.get("caveats"):
        L.append("**What this gate does not tell you**\n")
        L += [f"- {c}" for c in gate["caveats"]]
        L.append("")
    return L


def _mark(ok: bool) -> str:
    return "yes —" if ok else "no —"


def _economics_section(econ: dict) -> list[str]:
    """What the variable is (from the team's notes) and what its numbers mean."""
    if not econ:
        return []
    L = ["## Economic reading\n", "### What this variable is and why it might matter\n"]
    note = econ.get("note")
    if note:
        for label, field in [("Measures", "measures"), ("Channel", "channel"),
                             ("Typical lead", "typical_lead")]:
            if note.get(field):
                L.append(f"**{label}.** {note[field]}\n")
    else:
        sid = econ.get("series_id") or "this series"
        L.append(f"*No economic note on file for `{sid}`. Add an entry to "
                 f"`{econ['notes_file']}`; the screener does not invent one.*\n")

    if econ.get("per_target"):
        L.append("### What the results mean, target by target\n")
        L.append(f"*{econ['sign_convention']}*\n")
        for t in econ["per_target"]:
            L.append(f"**{t['target']}** (expected {t.get('expected_sign') or '—'}, "
                     f"observed {t.get('observed_sign') or '—'}: {t['check']})\n")
            L += [f"- {x}" for x in t["sentences"]]
            L.append("")

    if econ.get("diagnostics"):
        L.append("### What the diagnostics mean\n")
        L += [f"- {x}" for x in econ["diagnostics"]]
        L.append("")
    return L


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
    if ver.get("meaning"):
        verdict_word = ver["recommendation"].split(" —")[0]
        L.append(f"> **What {verdict_word} means:** {ver['meaning']}")
        if ver.get("strength"):
            L.append(">")
            L.append(f"> **Strength of the case:** {ver['strength']}")
        L.append("")
    if ver.get("reason"):
        L.append(f"*Why:* {ver['reason']}\n")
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

    L += _gate_section(ver.get("gate", {}))
    L += _economics_section(result.get("economics", {}))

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
