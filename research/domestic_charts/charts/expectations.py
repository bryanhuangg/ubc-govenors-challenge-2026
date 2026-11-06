"""Inflation expectations charts (slides 17 and 18, owner Yash).

Data in data/ is written by ../prep/build_expectations_data.py (Bank of Canada Valet):
    expect_surveys.csv    firms (Business Leaders' Pulse 1/2/5-year, monthly; BOS 2-year, quarterly) and consumers
                          (CSCE perceived, 1/2/5-year and their uncertainty, quarterly, dated to the fieldwork month)
    expect_bos_dist.csv   BOS: share of firms by expected inflation over the next 2 years, quarterly
    expect_breakeven.csv  long-term Government of Canada nominal and real return bond yields, daily, and breakeven
"""
from pathlib import Path

import matplotlib.dates as mdates
import pandas as pd

import boc_deck.graphs as bg
from boc_deck import chart, facts

DATA = Path(__file__).resolve().parents[1] / "data"
WAR = {"date": "2026-02-28", "label": "Iran War", "align": "right"}   # same date as the other team charts
START = "2019-01-01"
MPS_5Y = 2.0    # Market Participants Survey, Q2 2026 (June 11 to 18): median CPI inflation 5 years ahead
FIRMS, CONS, RED = bg.P["series"][0], bg.P["series"][1], bg.P["series"][2]


def _surveys():
    d = pd.read_csv(DATA / "expect_surveys.csv", parse_dates=["date"])
    return d[d.date >= START]


def _dist():
    d = pd.read_csv(DATA / "expect_bos_dist.csv", parse_dates=["date"])
    d["below_2"] = d.below_1 + d.one_two
    return d[d.date >= START].reset_index(drop=True)


def _be():
    return pd.read_csv(DATA / "expect_breakeven.csv", parse_dates=["date"])


def _q(ts):
    return f"{ts.year} Q{(ts.month - 1) // 3 + 1}"


def _years(ax, right, start=START):
    """Year ticks from `start` up to the last full year before `right` (no tick label cut off at the edge)."""
    ax.xaxis.set_major_locator(mdates.YearLocator(1))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.set_xlim(pd.Timestamp(start), pd.Timestamp(right))
    ax.set_xticks([pd.Timestamp(f"{y}-01-01") for y in range(pd.Timestamp(start).year, pd.Timestamp(right).year)])


def _target(ax, label=True, at="2023-03-01"):
    ax.axhline(2.0, color=bg.N("zero_line"), linewidth=1.1, linestyle=(0, (4, 3)), zorder=1.5)
    if label:
        ax.text(pd.Timestamp(at), 2.0, "2% target", va="bottom", ha="left",
                fontsize=bg.F("annotation") * 0.85, color=bg.N("muted"), style="italic")


def _end_label(ax, d, col, color, dy=0, fmt="{:.1f}%"):
    s = d.dropna(subset=[col]).iloc[-1]
    ax.annotate(fmt.format(s[col]), (s.date, s[col]), xytext=(6, dy), textcoords="offset points", va="center",
                fontsize=bg.F("annotation") * 1.15, fontweight="bold", color=color)


def _name(ax, x, y, text, color, ha="left", va="center"):
    """Series name written next to its line, in place of a legend."""
    ax.text(pd.Timestamp(x), y, text, ha=ha, va=va, fontsize=bg.F("annotation") * 1.1, fontweight="bold",
            color=color)


def _dots(ax, d, col, color):
    """Markers on the quarterly consumer series, so it reads as survey points rather than a continuous line."""
    s = d.dropna(subset=[col])
    ax.plot(s.date, s[col], linestyle="none", marker="o", markersize=3.2, color=color, zorder=5)


@chart("expect_short")
def expect_short(mode="slide", figsize=None):
    d = _surveys()
    panel = dict(y=["blp_1y", "csce_1y"], labels=[None, None], colors=[FIRMS, CONS], yfmt="{x:.0f}%", ylim=(1, 8))
    fig = bg.panel_chart(
        d, "date", [panel], mode=mode, figsize=figsize, events=[WAR],
        title="One-year expectations jumped with oil, then eased",
        subtitle=f"Expected inflation over the next 12 months, 2019 to {d.dropna(subset=['blp_1y']).date.iloc[-1]:%B %Y}.",
        source="Source: Bank of Canada, Business Leaders' Pulse (monthly, from November 2021) and Canadian Survey "
               "of Consumer Expectations (quarterly).",
        notes="Firms: Business Leaders' Pulse, average. Households: CSCE median, dated to the survey month.")
    ax = fig.axes[0]
    _years(ax, "2027-02-01")
    _target(ax)
    _dots(ax, d, "csce_1y", CONS)
    _name(ax, "2022-12-01", 7.25, "Households", "#9F6731")
    _name(ax, "2022-03-01", 5.6, "Firms", FIRMS, ha="right")
    _end_label(ax, d, "blp_1y", FIRMS, dy=-6)
    _end_label(ax, d, "csce_1y", "#9F6731", dy=6)
    pk = d.loc[d.date >= "2026-01-01"].sort_values("blp_1y").iloc[-1]
    ax.annotate(f"{pk.blp_1y:.1f}% in\n{pk.date:%B}", (pk.date, pk.blp_1y), xytext=(-14, 22), textcoords="offset points",
                ha="right", va="bottom", fontsize=bg.F("annotation"), color=FIRMS,
                arrowprops=dict(arrowstyle="-", color=FIRMS, linewidth=0.8))
    return fig


@chart("expect_long")
def expect_long(mode="slide", figsize=None):
    d = _surveys()
    panel = dict(y=["blp_5y", "csce_5y"], labels=[None, None], colors=[FIRMS, CONS], yfmt="{x:.0f}%",
                 ylim=(1.4, 5.6))
    fig = bg.panel_chart(
        d, "date", [panel], mode=mode, figsize=figsize, events=[WAR],
        title="Five-year expectations barely moved",
        subtitle=f"Expected inflation five years ahead, 2019 to {d.dropna(subset=['blp_5y']).date.iloc[-1]:%B %Y}.",
        source="Source: Bank of Canada, Business Leaders' Pulse, Canadian Survey of Consumer Expectations and "
               "Market Participants Survey (Q2 2026).",
        notes="Households' long-run expectations sit above 2% even in normal times (3.8% on average in 2019).")
    ax = fig.axes[0]
    _years(ax, "2027-02-01")
    ax.set_yticks([2, 3, 4, 5])
    _target(ax, label=False)
    _dots(ax, d, "csce_5y", CONS)
    _name(ax, "2019-03-01", 4.35, "Households", "#9F6731")
    _name(ax, "2021-09-01", 2.95, "Firms", FIRMS)
    _end_label(ax, d, "blp_5y", FIRMS, dy=-4)
    _end_label(ax, d, "csce_5y", "#9F6731", dy=4)
    ax.text(pd.Timestamp(START) + pd.Timedelta(days=40), MPS_5Y - 0.06,
            f"Financial forecasters: {MPS_5Y:.1f}% (= target)", va="top", ha="left",
            fontsize=bg.F("annotation") * 0.9, color=bg.N("muted"), style="italic")
    return fig


@chart("expect_firm_spread")
def expect_firm_spread(mode="slide", figsize=None):
    d = _dist()
    cats = [str(t.year) if t.month == 1 else "" for t in d.date]
    pale = "#DDAEA9"                              # brick red, lightened: history; the 2026 quarters in full red
    colors = [RED if t >= pd.Timestamp("2026-01-01") else pale for t in d.date]
    fig = bg.bar_chart(
        cats, {None: d.above_3.tolist()}, bar_colors=colors, ylim=(0, 100), yfmt="{x:.0f}%", mode=mode,
        figsize=figsize,
        title=f"{d.above_3.iloc[-1]:.0f}% of firms expect inflation above 3%",
        subtitle=f"Share of firms, next two years, quarterly, 2019 Q1 to {_q(d.date.iloc[-1])}.",
        source="Source: Bank of Canada, Business Outlook Survey.",
        notes="Share of all firms surveyed expecting average CPI inflation above 3% over the next two years.")
    ax = fig.axes[0]
    ax.tick_params(axis="x", length=0)
    ax.set_ylim(0, 100)
    ax.set_yticks([0, 25, 50, 75, 100])
    fs = bg.F("annotation") * 1.1
    pk = d.loc[d.above_3.idxmax()]
    ax.set_xlim(-0.8, len(d) + 0.6)
    ax.annotate(f"{pk.above_3:.0f}%\n{pk.date.year} peak", (d.above_3.idxmax(), pk.above_3), xytext=(0, 4),
                textcoords="offset points", ha="center", va="bottom", fontsize=fs, color=bg.N("muted"),
                linespacing=1.1)
    i = int(d.index[d.date == pd.Timestamp('2026-01-01')][0])   # last survey before the war
    ax.annotate(f"{d.above_3[i]:.0f}% before\nthe war", (i, d.above_3[i]), xytext=(-16, 52), textcoords="offset points",
                ha="right", va="bottom", fontsize=fs, fontweight="bold", color=RED, linespacing=1.1,
                arrowprops=dict(arrowstyle="-", color=RED, linewidth=0.8, shrinkA=2, shrinkB=2))
    ax.annotate(f"{d.above_3.iloc[-1]:.0f}%", (len(d) - 1, d.above_3.iloc[-1]), xytext=(0, 4),
                textcoords="offset points", ha="center", va="bottom", fontsize=fs, fontweight="bold", color=RED)
    return fig


@chart("expect_breakeven")
def expect_breakeven(mode="slide", figsize=None):
    d = _be()
    last_day = d.date.iloc[-1]
    start = "2024-01-01"                          # zoomed in so the 2.0% to 2.3% move is visible
    d = d[d.date >= start].set_index("date")[["breakeven"]].resample("W-FRI").mean().dropna().reset_index()
    panel = dict(y=["breakeven"], labels=[None], colors=[FIRMS], yfmt="{x:.1f}%", ylim=(1.5, 2.55))
    fig = bg.panel_chart(
        d, "date", [panel], mode=mode, figsize=figsize, events=[WAR],
        title=f"Market breakevens have eased to {d.breakeven.iloc[-1]:.1f}%",
        subtitle=f"Long-term nominal minus real return bond yield, weekly, 2024 to {last_day:%b %Y}.",
        source="Source: Bank of Canada (Government of Canada benchmark and real return bond yields); team calculations.",
        notes="Real return bonds have not been issued since 2022 and trade thinly; their liquidity premium biases "
              "breakevens down. About 0.1 pt of the rise is a one-day step on September 1, 2026.")
    ax = fig.axes[0]
    _years(ax, "2027-03-01", start=start)
    ax.set_yticks([1.5, 2.0, 2.5])
    _target(ax, at="2024-01-15")
    s = d.iloc[-1]
    ax.annotate(f"{s.breakeven:.1f}%", (s.date, s.breakeven), xytext=(6, 0), textcoords="offset points", ha="left",
                va="center", fontsize=bg.F("annotation") * 1.15, fontweight="bold", color=FIRMS)
    return fig


def _expect_facts():
    s = pd.read_csv(DATA / "expect_surveys.csv", parse_dates=["date"])
    dist = _dist()
    be = _be()
    blp = s.dropna(subset=["blp_1y"])
    since = blp[blp.date >= "2026-01-01"]
    pk = since.loc[since.blp_1y.idxmax()]
    pre = blp[blp.date == "2026-02-01"].iloc[0]
    last = blp.iloc[-1]
    cons = s.dropna(subset=["csce_1y"])
    c_last, c_pre = cons.iloc[-1], cons[cons.date < "2026-03-01"].iloc[-1]
    be_pre = be[be.date <= "2026-02-27"].iloc[-1]
    return dict(
        f1_pre=pre.blp_1y, f1_peak=pk.blp_1y, f1_peak_month=f"{pk.date:%B}", f1_last=last.blp_1y,
        f1_last_month=f"{last.date:%B}", f5_pre=pre.blp_5y, f5_last=last.blp_5y, f2_bos=s.bos_2y.dropna().iloc[-1],
        c1_last=c_last.csce_1y, c1_pre=c_pre.csce_1y, c5_last=c_last.csce_5y, c5_pre=c_pre.csce_5y,
        c5_2019=s.loc[s.date.dt.year == 2019, "csce_5y"].mean(), cunc_last=c_last.csce_unc_1y,
        cunc_2019=s.loc[s.date.dt.year == 2019, "csce_unc_1y"].mean(), mps_5y=MPS_5Y,
        above3_last=dist.above_3.iloc[-1], above3_pre=dist.above_3.iloc[-2], above3_q=_q(dist.date.iloc[-1]),
        above3_2022=dist.loc[dist.date.dt.year == 2022, "above_3"].max(),
        be_last=be.breakeven.iloc[-1], be_pre=be_pre.breakeven, be_date=f"{be.date.iloc[-1]:%B %-d}",
        be_2019=be.loc[be.date.dt.year == 2019, "breakeven"].mean(),
    )


@facts
def inflation_expectations():
    return _expect_facts()
