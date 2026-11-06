"""Housing slide (slide 14 of the final deck, owner Yash): shelter inflation and housing supply.

Data in data/ is written by ../prep/build_housing_data.py:
    housing_cpi.csv     CPI shelter components, 12-month % change (Table 18-10-0004-01)
    housing_starts.csv  CMHC housing starts, Canada, SAAR, thousands, with a 6-month average (Table 34-10-0158-01)
CMHC figures typed in below: the 2026 to 2028 starts forecast and the annual starts needed to restore 2019
affordability by 2036 (CMHC, as reported October 2026; both built on the pre-revision population count).
"""
from pathlib import Path

import matplotlib.dates as mdates
import pandas as pd

import boc_deck.graphs as bg
from boc_deck import chart, facts

DATA = Path(__file__).resolve().parents[1] / "data"
NEED = (417, 469)                                    # thousand units a year, CMHC
CMHC_FCST = {2026: 241.4, 2027: 223.4, 2028: 211.9}  # thousand units, CMHC housing market outlook
BROWN = "#9F6731"                                    # dark orange: readable text for the second series


def _cpi():
    return pd.read_csv(DATA / "housing_cpi.csv", parse_dates=["date"])


def _starts():
    return pd.read_csv(DATA / "housing_starts.csv", parse_dates=["date"])


@chart("shelter_cpi")
def shelter_cpi(mode="slide", figsize=None):
    d = _cpi()
    d = d[d.date >= "2019-01-01"].reset_index(drop=True)
    cv = bg.make_canvas(
        title="Shelter inflation has fallen below 2%",
        subtitle="CPI shelter, % change from a year earlier.",
        source="Source: Statistics Canada, Table 18-10-0004-01.",
        notes="", mode=mode, figsize=figsize)
    ax = cv.axes[0]
    ax.plot(d.date, d.shelter, color=bg.P["series"][0], linewidth=bg.line_width(mode) * 1.15, zorder=4)
    bg.style_axes(ax, "y", zero_line=True)
    ax.set_ylim(0, 8.5)
    ax.set_yticks([0, 2, 4, 6, 8])
    ax.yaxis.set_major_formatter(bg.fmt("{x:.0f}%"))
    ax.xaxis.set_major_locator(mdates.YearLocator(2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.set_xlim(pd.Timestamp("2018-11-01"), pd.Timestamp("2027-06-01"))
    fs = bg.F("annotation") * 1.15
    pk, last = d.loc[d.shelter.idxmax()], d.iloc[-1]
    ax.annotate(f"{pk.shelter:.1f}%", (pk.date, pk.shelter), xytext=(0, 6), textcoords="offset points", ha="center",
                va="bottom", fontsize=fs, fontweight="bold", color=bg.P["series"][0])
    ax.annotate(f"{last.shelter:.1f}%", (last.date, last.shelter), xytext=(6, 0), textcoords="offset points",
                va="center", fontsize=fs, fontweight="bold", color=bg.P["series"][2])
    ax.plot([last.date], [last.shelter], "o", color=bg.P["series"][2], markersize=6, zorder=5)
    return bg.finish(cv)


@chart("housing_starts")
def housing_starts(mode="slide", figsize=None):
    d = _starts()
    cv = bg.make_canvas(
        title="Canada is starting about half the homes it needs",
        subtitle="Housing starts, thousands a year, 6-month average.",
        source="Source: CMHC; Statistics Canada, Table 34-10-0158-01.",
        notes="", mode=mode, figsize=figsize)
    ax = cv.axes[0]
    ax.axhspan(*NEED, color=bg.P["band"], zorder=0.5, linewidth=0)
    ax.plot(d.date, d.starts_6m, color=bg.P["series"][0], linewidth=bg.line_width(mode) * 1.15, zorder=4)
    bg.style_axes(ax, "y", zero_line=False)
    ax.set_ylim(0, 520)
    ax.set_yticks([0, 100, 200, 300, 400, 500])
    ax.yaxis.set_major_formatter(bg.fmt("{x:.0f}k"))
    ax.xaxis.set_major_locator(mdates.YearLocator(5))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.set_xlim(pd.Timestamp("1999-07-01"), pd.Timestamp("2028-06-01"))
    fs = bg.F("annotation") * 1.15
    ax.text(pd.Timestamp("2000-06-01"), (NEED[0] + NEED[1]) / 2, "Needed to restore affordability (CMHC)",
            ha="left", va="center", fontsize=fs, fontweight="bold", color=bg.P["ink"])
    last = d.dropna(subset=["starts_6m"]).iloc[-1]
    ax.annotate(f"{last.starts_6m:.0f}k", (last.date, last.starts_6m), xytext=(6, 0), textcoords="offset points",
                va="center", fontsize=fs, fontweight="bold", color=bg.P["series"][0])
    return bg.finish(cv)


@facts
def housing_facts():
    c, s = _cpi().iloc[-1], _starts().dropna(subset=["starts_6m"]).iloc[-1]
    return dict(rent_last=c.rent, shelter_last=c.shelter, mic_last=c.mortgage_interest,
                housing_cpi_month=f"{c.date:%B %Y}", starts_last=s.starts_6m, starts_month=f"{s.date:%B %Y}",
                need_lo=NEED[0], need_hi=NEED[1], cmhc_2028=CMHC_FCST[2028])
