"""Charts that are not line or bar charts: build them from the low-level pieces.

make_canvas()  creates the figure with title block, footer and room for legend/event labels
style_axes()   applies the frame, grid and tick style from style/graphs.toml
finish()       fits margins and draws the legend
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

import boc_deck.graphs as bg
from boc_deck import chart

DATA = Path(__file__).resolve().parents[1] / "data"


@chart("diesel_vs_brent")
def diesel_vs_brent(mode="slide", figsize=None):
    d = pd.read_csv(DATA / "fuel_freight_monthly.csv", parse_dates=["date"]).dropna(subset=["diesel_yoy", "brent_yoy"])
    d = d[d.date >= "2023-01-01"]
    old, new = d.iloc[:-12], d.iloc[-12:]
    labels = ["Jan 2023 to Sep 2025", "Last 12 months"]
    cv = bg.make_canvas(
        title="Diesel prices move more than crude", mode=mode, figsize=figsize,
        subtitle="Year-over-year changes, monthly since 2023.",
        source="Source: EIA via FRED; Bank of Canada Governor's Challenge team.",
        notes="Each dot is a month; the last twelve months are highlighted.", legend_labels=labels, xlabel=True)
    ax = cv.axes[0]
    c0, c1 = bg.P["primary"], bg.P["accent"]
    size = bg.S().graphs.lines.marker_size * cv.scale
    ax.scatter(old.brent_yoy, old.diesel_yoy, s=size, color=c0, linewidth=0, zorder=3)
    ax.scatter(new.brent_yoy, new.diesel_yoy, s=size, color=c1, linewidth=0, zorder=4)
    ax.xaxis.set_major_formatter(bg.fmt("{x:.0f}%"))
    ax.yaxis.set_major_formatter(bg.fmt("{x:.0f}%"))
    ax.set_xlabel("Brent, year-over-year change", labelpad=6)
    ax.set_ylabel("Diesel, year-over-year change", labelpad=8)
    bg.style_axes(ax, "both")
    handles = [plt.Line2D([0], [0], marker="o", linestyle="", color=c, markersize=9) for c in (c0, c1)]
    return bg.finish(cv, handles, labels)
