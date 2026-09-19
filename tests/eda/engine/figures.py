"""Diagnostic charts for one screened variable.

Matplotlib is imported inside :func:`make_figures` so that importing the
screener for its numbers does not pay for a plotting backend.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from .config import BREAK_DATES
from .series import TRANSFORM_LABELS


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
