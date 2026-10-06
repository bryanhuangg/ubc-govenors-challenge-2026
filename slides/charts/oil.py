"""Oil price charts. Add a chart: write a function, decorate it with @chart("name"), reference "name" in content/deck.toml.

Every chart function takes `mode` ("standalone" or "slide") and `figsize` and returns the figure from a boc_deck.graphs
function. Colours, fonts and line widths come from style/*.toml, so nothing about the look is set here.
"""
from pathlib import Path

import pandas as pd

import boc_deck.graphs as bg
from boc_deck import chart

DATA = Path(__file__).resolve().parents[1] / "data"

EVENTS = {
    "war": {"date": "2026-02-28", "label": "28 Feb 2026\nIran war begins", "align": "right"},
    "ceasefire": {"date": "2026-07-08", "label": "8 Jul 2026\nCeasefire collapses", "align": "center"},
    "yemen": {"date": "2026-07-23", "label": "23 Jul 2026\nTanker attacks", "align": "left"},
}


@chart("crude_prices")
def crude_prices(mode="slide", figsize=None):
    d = pd.read_csv(DATA / "oil_prices_daily.csv", parse_dates=["date"])
    events = [EVENTS["war"], dict(EVENTS["ceasefire"], align="right"), EVENTS["yemen"]]
    if mode == "slide":              # slide-size text leaves room for two labels only
        events = [EVENTS["war"], EVENTS["ceasefire"]]
    return bg.line_chart(
        d, "date", ["brent", "wti"], ["Brent crude", "WTI crude"], mode=mode, figsize=figsize, events=events,
        title="Crude oil prices spiked after the Iran war began",
        subtitle="Daily spot prices, January 2025 to September 2026.",
        source="Source: U.S. Energy Information Administration (RBRTE, RWTC); Bank of Canada Governor's Challenge team.",
        notes="Business-day observations. Dashed lines mark the dated events named above the chart.",
        ylabel="Dollars per barrel", yfmt="${x:,.0f}", ylim=(40, 150), date_every=3)


@chart("fuel_prices")
def fuel_prices(mode="slide", figsize=None):
    d = pd.read_csv(DATA / "fuel_freight_monthly.csv", parse_dates=["date"])
    d = d[d.date >= "2024-01-01"]
    panels = [
        dict(y=["brent"], labels=[None], ylabel="Brent, $/bbl", ycolor=True, yfmt="${x:,.0f}", ylim=(40, 130),
             note="Higher = costlier crude", colors=[bg.P["primary"]]),
        dict(y=["diesel_yoy", "jet_yoy", "trucking_yoy"], labels=["Diesel", "Jet fuel", "Trucking (PPI)"],
             ylabel="Year-over-year", yfmt="{x:.0f}%", ylim=(-40, 140)),
    ]
    events = [EVENTS["war"], dict(EVENTS["ceasefire"], align="center")]
    return bg.panel_chart(
        d, "date", panels, mode=mode, figsize=figsize, events=events, height_ratios=[1, 1.35], date_every=6,
        title="Fuel prices followed crude higher; trucking costs moved much less",
        subtitle="Monthly, January 2024 to September 2026. Fuel and trucking are year-over-year changes.",
        source="Source: EIA; U.S. Bureau of Labor Statistics (via FRED); Bank of Canada Governor's Challenge team.",
        notes="Markers show timing, not causal effects.")
