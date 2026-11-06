"""Domestic labour market and slack charts (slides 15 and 16 of the final deck, owner Yash).

Data in data/ is written by ../prep/build_labour_data.py, except where noted:
    lfs_headline.csv   LFS 14-10-0287-01: unemployment rate (15+, 25-54), labour force and employment indices
    wages_prices.csv   LFS average hourly wage growth (14-10-0063-01, y/y, 3-month average) and CPI / CPI-trim (Valet)
    lfs_flows.csv      job-finding and separation rates from LFS 14-10-0342-01 (Shimer 2012 method), 12-month averages
    slack_gap.csv      Bank of Canada output-gap estimates (Valet): MPR, integrated framework, multivariate filter
    speed_limit.csv    GDP growth vs the growth that holds unemployment steady (Okun difference form with population
                       growth, fitted 2003 to 2019; ../prep/build_speed_limit.py, same fit as
                       research/okun_deep_dive/okun2.py)
    slack_checks.csv   output gap implied by robust slack checks, with 68% intervals where available
                       (../prep/build_slack_checks.py, from research/okun_deep_dive/results_part5.txt)
    productivity.csv   business-sector output per hour (36-10-0206-01) and its 2010-19 trend, unit labour cost growth
"""
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import boc_deck.graphs as bg
from boc_deck import chart, facts

DATA = Path(__file__).resolve().parents[1] / "data"
PRE = ("2015-01-01", "2019-12-31")
RECENT = ("2017-01-01", "2019-12-31")   # second benchmark: the research briefing quotes 2017 to 2019
MPR_Q3 = ("2026-07-01", -1.25, -0.25)  # October 2026 MPR range for the 2026 Q3 output gap


def _lfs():
    return pd.read_csv(DATA / "lfs_headline.csv", parse_dates=["date"])


def _flows():
    return pd.read_csv(DATA / "lfs_flows.csv", parse_dates=["date"])


def _years(ax, step, right=None):
    """Year ticks every `step` years; optionally widen the right edge to make room for end labels."""
    ax.xaxis.set_major_locator(mdates.YearLocator(step))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    if right is not None:
        ax.set_xlim(right=pd.Timestamp(right))


def _q(ts):
    return f"{ts.year} Q{(ts.month - 1) // 3 + 1}"


def _pre_mean(d, col, window=PRE):
    return d.loc[d.date.between(*window), col].mean()


@chart("unemployment_rate")
def unemployment_rate(mode="slide", figsize=None):
    d = _lfs()
    d["unemp_c"] = d.unemp.clip(upper=8.6)               # 2020 peak (14.2%) is off scale
    panel = dict(y=["unemp_c", "unemp_2554"], labels=["15 and over", "Core age, 25 to 54"], ylabel="Per cent",
                 yfmt="{x:.0f}%", ylim=(3.8, 8.6))
    last = d.iloc[-1]
    fig = bg.panel_chart(
        d, "date", [panel], mode=mode, figsize=figsize, date_every=24,
        title="Unemployment is back up to its pre-pandemic range",
        subtitle=f"Unemployment rate, monthly, seasonally adjusted, 2015 to {last.date:%B %Y}.",
        source="Source: Statistics Canada, Labour Force Survey, Table 14-10-0287-01.",
        notes=f"Dashed lines: 2015 to 2019 ({_pre_mean(d, 'unemp'):.1f}%) and 2017 to 2019 "
              f"({_pre_mean(d, 'unemp', RECENT):.1f}%) averages, ages 15 and over. The 2020 peak (14.2%) is cut off.")
    ax = fig.axes[0]
    _years(ax, 2, right="2027-09-01")
    for window, lab, va in ((PRE, "2015–19", "bottom"), (RECENT, "2017–19", "top")):
        v = _pre_mean(d, "unemp", window)
        ax.axhline(v, color=bg.N("zero_line"), linewidth=1.1, linestyle=(0, (4, 3)), zorder=1.5)
        ax.text(pd.Timestamp("2027-08-01"), v - 0.05, lab, va="top", ha="right",
                fontsize=bg.F("annotation") * 0.8, color=bg.N("muted"), style="italic")
    fs = bg.F("annotation") * 1.15
    ax.annotate(f"{last.unemp:.1f}%", (last.date, last.unemp), xytext=(6, 4), textcoords="offset points",
                fontsize=fs, fontweight="bold", color=bg.P["series"][0], va="bottom")
    ax.annotate(f"{last.unemp_2554:.1f}%", (last.date, last.unemp_2554), xytext=(6, -10), textcoords="offset points",
                fontsize=fs, fontweight="bold", color=bg.P["series"][1], va="top")
    ax.text(pd.Timestamp("2019-09-01"), 8.5, "2020 peak\n14.2%, off scale", ha="right", fontsize=bg.F("annotation"),
            color=bg.N("muted"), style="italic", va="top")
    return fig


WAR = {"date": "2026-02-28", "label": "Iran War", "align": "right"}   # same date as Luke's oil charts


@chart("wages_prices")
def wages_prices(mode="slide", figsize=None):
    d = pd.read_csv(DATA / "wages_prices.csv", parse_dates=["date"])
    d = d[d.date >= "2025-10-01"]
    panel = dict(y=["lfs_wage_3m", "cpi"], labels=[None, None], colors=[bg.P["series"][1], bg.P["series"][0]],
                 yfmt="{x:.0f}%", ylim=(0, 5.4))
    fig = bg.panel_chart(
        d, "date", [panel], mode=mode, figsize=figsize, events=[WAR], date_every=2,
        title="Wage growth has slowed while inflation rose",
        subtitle="% change from a year earlier; wages are a 3-month average.",
        source="Source: Statistics Canada, Table 14-10-0063-01; Bank of Canada (CPI); team calculations.",
        notes="")
    ax = fig.axes[0]
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))
    ax.set_xlim(pd.Timestamp("2025-09-15"), pd.Timestamp("2026-11-15"))
    ax.set_xticks([pd.Timestamp(m) for m in ("2025-11-01", "2026-01-01", "2026-03-01", "2026-05-01", "2026-07-01",
                                             "2026-09-01")])
    fs = bg.F("annotation") * 1.15
    for col, c, name, dy in (("lfs_wage_3m", "#9F6731", "Wages", -6), ("cpi", bg.P["series"][0], "CPI", 6)):
        s = d.dropna(subset=[col]).iloc[-1]
        ax.annotate(f"{name} {s[col]:.1f}%", (s.date, s[col]), xytext=(7, dy), textcoords="offset points",
                    va="top" if dy < 0 else "bottom", fontsize=fs, fontweight="bold", color=c)
    pk = d.loc[d.lfs_wage_3m.idxmax()]
    ax.annotate(f"{pk.lfs_wage_3m:.1f}%", (pk.date, pk.lfs_wage_3m), xytext=(0, 7), textcoords="offset points",
                ha="center", va="bottom", fontsize=fs, fontweight="bold", color="#9F6731")
    return fig


@chart("job_flows")
def job_flows(mode="slide", figsize=None):
    d = _flows()
    jf_pre, sep_pre = _pre_mean(d, "job_finding", RECENT), _pre_mean(d, "separation", RECENT)
    panels = [
        dict(y=["job_finding"], labels=[None], yfmt="{x:.0f}%", ylim=(25, 45), hline=jf_pre,
             note="Unemployed finding a job, per month"),
        dict(y=["separation"], labels=[None], yfmt="{x:.1f}%", ylim=(2.0, 4.5), hline=sep_pre,
             note="Employed losing a job, per month", note_color="#9F6731", colors=[bg.P["series"][1]]),
    ]
    fig = bg.panel_chart(
        d, "date", panels, mode=mode, figsize=figsize, date_every=60,
        title="Hiring has stalled; job losses have not risen",
        subtitle=f"Share per month, 12-month average, to {d.date.iloc[-1]:%B %Y}.",
        source="Source: Statistics Canada, Tables 14-10-0342-01 and 14-10-0287-01; team calculations (Shimer 2012).",
        notes="")
    last = d.iloc[-1]
    for ax, col, f, pre in zip(fig.axes[:2], ("job_finding", "separation"), ("{:.0f}%", "{:.1f}%"),
                               (jf_pre, sep_pre)):
        _years(ax, 5, right="2029-06-01")
        ax.annotate(f.format(last[col]), (last.date, last[col]), xytext=(6, 0), textcoords="offset points",
                    fontsize=bg.F("annotation") * 1.15, fontweight="bold",
                    color="#9F6731" if col == "separation" else ax.lines[0].get_color(), va="center")
        ax.text(pd.Timestamp("2029-05-01"), pre, "2017–19",
                ha="right", va="bottom", fontsize=bg.F("annotation") * 0.85, color=bg.N("muted"), style="italic",
                linespacing=1.05)
    return fig


@chart("slack_checks")
def slack_checks(mode="slide", figsize=None):
    d = pd.read_csv(DATA / "slack_checks.csv")          # last row (the Bank) plots at the top
    q3, lo, hi = MPR_Q3
    cv = bg.make_canvas(
        title="Slack is shrinking: most checks sit in the top half of the Bank's range",
        subtitle="Implied output gap, % of potential output. Whiskers: 68% intervals.",
        source="Source: Bank of Canada (INDINF_OUTGAPMPR_Q, INDINF_OUTGAPR_Q, Business Outlook Survey, October 2026 MPR); "
               "Statistics Canada LFS; team calculations.",
        notes="Okun checks: the Bank's real-time gaps fitted on real-time unemployment, 2011 to 2019; or u* drifting "
              "0.13 pt a year (the 2003 to 2019 pace). Survey checks: Bank gap fitted to 2003 to 2019 survey shares.",
        mode=mode, figsize=figsize)
    ax = cv.axes[0]
    y = np.arange(len(d))
    ax.axvspan(lo, hi, color=bg.P["band"], zorder=0.5, linewidth=0)
    ax.text((lo + hi) / 2, len(d) - 0.4, f"October MPR range, Q3\n{lo:.2f}% to {hi:.2f}%".replace("-", "−"), ha="center",
            va="bottom", fontsize=bg.F("annotation") * 0.9, color=bg.N("muted"), style="italic", linespacing=1.15)
    cols = [bg.P["series"][0] if k == "bank" else bg.P["series"][1] for k in d.kind]
    ax.hlines(y, 0, d.gap, color=bg.N("grid"), linewidth=1.2, zorder=1)
    w = d.dropna(subset=["lo", "hi"])
    ax.hlines(w.index, w.lo, w.hi, color=bg.P["series"][1], linewidth=2.2, zorder=3)
    ax.vlines(np.r_[w.lo, w.hi], np.r_[w.index, w.index] - 0.12, np.r_[w.index, w.index] + 0.12,
              color=bg.P["series"][1], linewidth=2.2, zorder=3)
    ax.scatter(d.gap, y, s=bg.S().graphs.lines.marker_size * cv.scale * 1.6, color=cols, zorder=4, linewidth=0)
    for yi, v, right, c in zip(y, d.gap, d.hi.fillna(d.gap), cols):
        ax.annotate(f"{v:.2f}".rstrip("0").replace("-", "−") + "%", (max(v, right), yi), xytext=(7, 0),
                    textcoords="offset points", ha="left", va="center", fontsize=bg.F("annotation") * 1.05,
                    fontweight="bold", color=c, zorder=5,
                    bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.9))
    ax.set_yticks(y)
    ax.set_yticklabels(d.label)
    ax.set_ylim(-0.6, len(d) + 0.2)
    ax.set_xlim(-2.0, 1.0)
    ax.xaxis.set_major_formatter(bg.fmt("{x:.1f}%"))
    bg.style_axes(ax, "x", zero_line=False)
    ax.axvline(0, color=bg.N("zero_line"), linewidth=1.1, zorder=1.5)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    return bg.finish(cv)


@chart("speed_limit")
def speed_limit(mode="slide", figsize=None):
    d = pd.read_csv(DATA / "speed_limit.csv", parse_dates=["date"])
    d = d[d.date >= "2022-01-01"].reset_index(drop=True)
    cv = bg.make_canvas(
        title="The growth needed to keep unemployment flat fell to 1%",
        subtitle=f"Real GDP, % change from a year earlier, to {_q(d.date.iloc[-1])}.",
        source="Source: Statistics Canada (real GDP 36-10-0104-01; LFS 14-10-0287-01); Bank of Canada; team calculations.",
        notes="",
        mode=mode, figsize=figsize)
    ax = cv.axes[0]
    lw = bg.line_width(mode)
    c0, c1 = bg.P["series"][0], bg.P["series"][1]
    ax.fill_between(d.date, d.gdp_growth, d.breakeven, where=(d.gdp_growth < d.breakeven).to_numpy(),
                    interpolate=True, color=bg.P["band"], linewidth=0, zorder=1)
    ax.plot(d.date, d.breakeven, color=c1, linewidth=lw, zorder=3)
    ax.plot(d.date, d.gdp_growth, color=c0, linewidth=lw, zorder=4)
    ax.set_ylim(-0.5, 6.5)
    ax.yaxis.set_major_formatter(bg.fmt("{x:.0f}%"))
    bg.style_axes(ax, "both", zero_line=True)
    _years(ax, 1)
    last = d.iloc[-1]
    ax.set_xlim(d.date.iloc[0] - pd.Timedelta(days=45), last.date + pd.Timedelta(days=230))
    fs = bg.F("annotation") * 1.1
    # Line names on the lines, values at the ends: no legend to read across to.
    ax.text(pd.Timestamp("2022-07-15"), 5.75, "Real GDP growth", fontsize=fs, fontweight="bold", color=c0,
            va="center", ha="left")
    ax.text(pd.Timestamp("2021-12-15"), 1.15, "Growth that holds\nunemployment steady", fontsize=fs,
            fontweight="bold", color="#9F6731", va="top", ha="left", linespacing=1.15)
    pk = d.loc[d.date == "2024-04-01"].iloc[0]
    ax.annotate(f"{pk.breakeven:.1f}%", (pk.date, pk.breakeven), xytext=(0, 7), textcoords="offset points",
                ha="center", va="bottom", fontsize=fs, fontweight="bold", color="#9F6731")
    ax.annotate(f"{last.breakeven:.1f}%", (last.date, last.breakeven), xytext=(6, -8), textcoords="offset points",
                va="center", fontsize=fs, fontweight="bold", color="#9F6731")
    ax.annotate(f"{last.gdp_growth:.1f}%", (last.date, last.gdp_growth), xytext=(6, 8), textcoords="offset points",
                va="center", fontsize=fs, fontweight="bold", color=c0)
    return bg.finish(cv)


@chart("gdp_quarterly")
def gdp_quarterly(mode="slide", figsize=None):
    d = pd.read_csv(DATA / "gdp_quarterly.csv", parse_dates=["date"])
    cv = bg.make_canvas(
        title="Growth is set to slow again in Q4",
        subtitle="Real GDP, % change from the previous quarter, annualized. Dashed line: Bank's potential growth, "
                 "about 1½%.",
        source="Source: Statistics Canada, Table 36-10-0104-01; Bank of Canada (October 2026 MPR).",
        notes="", mode=mode, figsize=figsize)
    ax = cv.axes[0]
    x = np.arange(len(d))
    teal, pale = bg.P["series"][0], "#9DC3D2"
    cols = [teal if k == "actual" else pale for k in d.kind]
    ax.bar(x, d.growth, width=0.62, color=cols, zorder=3, linewidth=0)
    for xi, k in zip(x, d.kind):
        if k != "actual":
            ax.bar(xi, d.growth[xi], width=0.62, color="none", edgecolor=teal, linewidth=1.2, linestyle=(0, (3, 2)), zorder=4)
    pot = 1.45                                           # Bank: potential growth "just under 1½%" in 2026
    ax.axhline(pot, color=bg.P["series"][1], linewidth=1.6, linestyle=(0, (4, 3)), zorder=5)
    fs = bg.F("annotation") * 1.1
    for xi, v in zip(x, d.growth):
        ax.text(xi, v + (0.12 if v >= 0 else -0.12), f"{v:.1f}".replace("-", "−"), ha="center",
                va="bottom" if v >= 0 else "top", fontsize=fs * 0.9, color=bg.N("text"))
    ax.set_xticks(x)
    ax.set_xticklabels([("Q3*" if k == "bank_estimate" else "Q4*" if k == "bank_forecast" else f"Q{(t.month - 1) // 3 + 1}")
                        + ("\n" + str(t.year) if t.month == 1 else "\n ") for t, k in zip(d.date, d.kind)])
    bg.style_axes(ax, "y", zero_line=True)
    ax.set_ylim(-1.8, 4.2)
    ax.set_yticks([-1, 0, 1, 2, 3, 4])
    ax.yaxis.set_major_formatter(bg.fmt("{x:.0f}%"))
    ax.tick_params(axis="x", length=0)
    ax.text(len(d) - 0.6, -1.65, "*Bank of Canada estimate and forecast", ha="right", va="bottom",
            fontsize=fs * 0.8, color=bg.N("muted"), style="italic")
    return bg.finish(cv)


@chart("productivity_trend")
def productivity_trend(mode="slide", figsize=None):
    d = pd.read_csv(DATA / "productivity.csv", parse_dates=["date"]).dropna(subset=["lp"])
    gap = 100 * np.log(d.lp.iloc[-1] / d.trend.iloc[-1])
    panel = dict(y=["lp", "trend"], labels=[None, None], yfmt="{x:.0f}", styles=["-", (0, (5, 3))],
                 colors=[bg.P["series"][0], bg.N("muted")])
    fig = bg.panel_chart(
        d, "date", [panel], mode=mode, figsize=figsize, date_every=48,
        title="Productivity is below its pre-pandemic trend",
        subtitle=f"Output per hour worked, quarterly, 2010 Q1 to {_q(d.date.iloc[-1])}, 2017 = 100.",
        source="Source: Statistics Canada, Table 36-10-0206-01; team calculations.",
        notes="Trend: log-linear fit to 2010 Q1 to 2019 Q4, extended. Gap is the log difference in the latest quarter. "
              "The 2020 spike is a composition effect: low-paid jobs were lost first.")
    ax = fig.axes[0]
    _years(ax, 2)
    post = d[d.date >= "2020-01-01"]
    ax.fill_between(post.date, post.lp, post.trend, where=post.trend > post.lp, color=bg.P["band"], linewidth=0,
                    zorder=1)
    fs = bg.F("annotation") * 1.1
    ax.text(pd.Timestamp("2019-10-01"), d.lp.max() - 1, "Output per hour", ha="right", va="center", fontsize=fs,
            fontweight="bold", color=bg.P["series"][0])
    t0 = d.loc[d.date == "2024-01-01"].iloc[0]
    ax.annotate("2010 to 2019 trend, extended", (t0.date, t0.trend), xytext=(pd.Timestamp("2026-06-01"), 94),
                textcoords="data", ha="right", va="center", fontsize=fs, color=bg.N("muted"),
                arrowprops=dict(arrowstyle="-", color=bg.N("muted"), linewidth=0.8, shrinkA=8, shrinkB=1))
    ax.annotate(f"{abs(gap):.1f}% below trend", (d.date.iloc[-1], d.trend.iloc[-1]), xytext=(0, 10),
                textcoords="offset points", ha="right", va="bottom", fontsize=bg.F("annotation") * 1.15,
                fontweight="bold", color=bg.P["ink"])
    return fig


def _wage_facts():
    w = pd.read_csv(DATA / "wages_prices.csv", parse_dates=["date"])
    since = w[w.date >= "2026-01-01"]
    pk = since.loc[since.lfs_wage_3m.idxmax()]
    lw, lc = w.dropna(subset=["lfs_wage_3m"]).iloc[-1], w.dropna(subset=["cpi"]).iloc[-1]
    return dict(wage_peak=pk.lfs_wage_3m, wage_peak_month=f"{pk.date:%B}", wage_last=lw.lfs_wage_3m,
                wage_last_month=f"{lw.date:%B}", cpi_last=lc.cpi, cpi_last_month=f"{lc.date:%B}",
                cpi_feb=w.loc[w.date == "2026-02-01", "cpi"].iloc[0])


def _speed_facts():
    s = pd.read_csv(DATA / "speed_limit.csv", parse_dates=["date"])
    pk, last = s.loc[s.date == "2024-04-01"].iloc[0], s.iloc[-1]
    return dict(be_2024=pk.breakeven, pop_2024=pk.pop_growth, be_last=last.breakeven, pop_last=last.pop_growth,
                g_last=last.gdp_growth, speed_q=_q(last.date))


@facts
def labour_and_slack():
    l, f = _lfs(), _flows()
    g = pd.read_csv(DATA / "slack_gap.csv", parse_dates=["date"]).dropna(subset=["gap_mpr"])
    p = pd.read_csv(DATA / "productivity.csv", parse_dates=["date"]).dropna(subset=["lp"])
    ll, fl, gl, pl = l.iloc[-1], f.iloc[-1], g.iloc[-1], p.iloc[-1]
    return dict(
        u_last=ll.unemp, u_date=f"{ll.date:%B %Y}", u_pre=_pre_mean(l, "unemp"), u_2554=ll.unemp_2554,
        u_peak=l.loc[l.date >= "2023-01-01", "unemp"].max(),
        **_wage_facts(), **_speed_facts(),
        u_recent=_pre_mean(l, "unemp", RECENT), jf_recent=_pre_mean(f, "job_finding", RECENT),
        jf_last=fl.job_finding, jf_pre=_pre_mean(f, "job_finding"), sep_last=fl.separation,
        sep_pre=_pre_mean(f, "separation"), lt_share=fl.lt_share, lt_pre=_pre_mean(f, "lt_share"),
        flows_date=f"{fl.date:%B %Y}",
        gap_mpr=gl.gap_mpr, gap_emvf=gl.gap_emvf,
        lp_gap=100 * np.log(pl.lp / pl.trend), lp_gap_abs=abs(100 * np.log(pl.lp / pl.trend)), ulc_last=pl.ulc,
        ulc_pre=p.loc[p.date.between(*PRE), "ulc"].mean(),
    )
