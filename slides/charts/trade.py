"""Trade charts."""
from pathlib import Path

import pandas as pd

import boc_deck.graphs as bg
from boc_deck import chart

DATA = Path(__file__).resolve().parents[1] / "data"


@chart("energy_exports")
def energy_exports(mode="slide", figsize=None):
    d = pd.read_csv(DATA / "canada_energy_trade.csv", parse_dates=["date"])
    d["year"] = d.date.dt.year
    g = d.groupby("year")[["export_crude", "export_gas", "export_refined"]].mean().round(2)
    cats = [str(y) if y < 2026 else "2026*" for y in g.index]
    w = (figsize or (bg.S().graphs.size.slide_default if mode == "slide" else bg.S().graphs.size.standalone))[0]
    return bg.bar_chart(
        cats, {"Crude oil": g.export_crude.tolist(), "Natural gas": g.export_gas.tolist(),
               "Refined products": g.export_refined.tolist()},
        kind="grouped", mode=mode, figsize=figsize, band=(len(cats) - 1, len(cats) - 1, "Iran war\nyear"),
        ylabel="Average monthly exports, $ billions" if w >= 8 else "$ billions per month", yfmt="${x:,.0f}", ylim=(0, 16),
        value_labels="{v:.1f}" if w >= 8 else None,        # too crowded in a half-width chart
        title="Canadian energy exports are higher in 2026",
        subtitle="Average monthly value of exports by product, 2021 to 2026.",
        source="Source: Statistics Canada, Table 12-10-0163-01 (seasonally adjusted, customs basis).",
        notes="*2026 = January to July average.")
