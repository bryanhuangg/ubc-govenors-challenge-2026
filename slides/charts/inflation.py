"""Inflation charts."""
from pathlib import Path

import numpy as np
import pandas as pd

import boc_deck.graphs as bg
from boc_deck import chart

DATA = Path(__file__).resolve().parents[1] / "data"


@chart("cpi_contributions")
def cpi_contributions(mode="slide", figsize=None):
    d = pd.read_csv(DATA / "cpi_class_contrib.csv", parse_dates=["date"])
    cats = [f"{m:%b}\n{m:%y}" if m.month in (1, 4, 7, 10) else "" for m in d.date]
    P = bg.P
    return bg.bar_chart(
        cats, {"High oil sensitivity": d.high.tolist(), "Medium": d.mid.tolist(), "Low": d.low.tolist(),
               "Residual": d.resid.tolist()},
        kind="stacked", mode=mode, figsize=figsize, line=("Published CPI inflation", d.headline.tolist()),
        colors=[P["accent"], P["series"][2], P["primary"], P["series"][3]],
        ylabel="Percentage points", yfmt="{x:.0f} pp",
        title="Oil-sensitive goods have added about a point to CPI inflation since April",
        subtitle="Contribution to year-over-year CPI inflation by oil-sensitivity class, 2025 to 2026.",
        source="Source: Statistics Canada, Tables 18-10-0004-01 and 18-10-0007-01; team calculations.",
        notes="Classes are estimated from a distributed-lag regression on crude oil prices.")


@chart("passthrough_ranking")
def passthrough_ranking(mode="slide", figsize=None):
    d = pd.read_csv(DATA / "passthrough_sensitivity.csv")
    vals = d.full.fillna(d.partial)
    P = bg.P
    cols = [P["primary"] if not np.isnan(f) else P["accent"] for f in d.full]
    return bg.bar_chart(
        d.label.tolist(), {"Pass-through": vals.tolist()}, orientation="h", kind="grouped", mode=mode,
        figsize=figsize, bar_colors=cols,
        legend_items=[("Full pass-through", P["primary"]), ("Partial pass-through", P["accent"])],
        value_labels="{v:.2f}", ylabel="Measured pass-through ratio", yfmt="{x:.1f}", ylim=(0, 3),
        title="Agriculture shows the strongest pass-through of oil costs",
        subtitle="Measured pass-through ratio by industry, 2026 versus 2025.",
        source="Source: Statistics Canada IPPI and CSBC; team calculations.",
        notes="A ratio of 1 means cost increases are passed on one for one.")
