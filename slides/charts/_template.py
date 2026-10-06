"""Copy this file to charts/<your_topic>.py to add charts. Files starting with an underscore are not loaded.

1. Put your data in data/ (CSV).
2. Write a function that returns a figure from boc_deck.graphs and decorate it with @chart("name").
3. Use "name" in content/deck.toml:   [[slide]]  type = "chart"  chart = "name"  section = 2
4. Preview it on its own:   python build.py charts name

Available functions in boc_deck.graphs:
    line_chart(df, x, y, labels, ...)     panel_chart(df, x, panels, ...)     bar_chart(categories, series, ...)
    make_canvas / style_axes / finish     for anything else (see relationships.py)
Shared keyword arguments: title, subtitle, source, notes, mode, figsize, ylabel, yfmt, events, band.
Always pass mode=mode and figsize=figsize through so the chart works both standalone and on a slide.
"""
from pathlib import Path

import pandas as pd

import boc_deck.graphs as bg
from boc_deck import chart

DATA = Path(__file__).resolve().parents[1] / "data"


@chart("my_chart")
def my_chart(mode="slide", figsize=None):
    df = pd.read_csv(DATA / "my_data.csv", parse_dates=["date"])
    return bg.line_chart(
        df, "date", ["series_a", "series_b"], ["Series A", "Series B"], mode=mode, figsize=figsize,
        title="State the finding in one line",
        subtitle="Frequency, period and units.",
        source="Source: provider, table ID.",
        notes="Caveats, sample, what markers mean.",
        ylabel="Units", yfmt="{x:,.0f}")
