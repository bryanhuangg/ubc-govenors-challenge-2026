"""VAR forecast section (slides 18 and 19): the final SBVAR's forecasts and the policy-path scenarios.

Data come from the model notebooks, which write them here on every run:
    data/var_forecast.csv       notebooks/2026-10-06_sbvar_cpi_trim.ipynb     (CPI total, CPI-trim, policy rate)
    data/var_policy_paths.csv   notebooks/2026-10-11_sbvar_policy_paths.ipynb (hold, hike now, hold then hike)
"""
from pathlib import Path

import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

import boc_deck.graphs as bg
from boc_deck import chart, facts

DATA = Path(__file__).resolve().parents[1] / "data"
SOURCE = "Source: Statistics Canada; Bank of Canada; team SBVAR (bsvars, 8 lags, data to 2026Q2)."
PATHS = [("hold", "Hold at 2.25%"), ("hike now", "Hike 25 bp now"),
         ("hold, hike in 2026Q4", "Hold, hike in 2026Q4"), ("hold, hike in 2027Q1", "Hold, hike in 2027Q1")]


def _forecast():
    return pd.read_csv(DATA / "var_forecast.csv", parse_dates=["date"])


def _paths():
    return pd.read_csv(DATA / "var_policy_paths.csv", parse_dates=["date"])


def _line(color, style="-"):
    return Line2D([0], [0], color=color, linewidth=bg.S().graphs.legend.handle_width, linestyle=style,
                  solid_capstyle="butt")


def _history_and_forecast(ax, d, col, color, lw, band=True):
    """Solid history, dashed forecast joined to the last actual, optional 68% band."""
    h, f = d[d.forecast == 0], d[d.forecast == 1]
    ax.plot(h.date, h[col], color=color, linewidth=lw, zorder=4)
    ax.plot(pd.concat([h.date.tail(1), f.date]), pd.concat([h[col].tail(1), f[col]]), color=color, linewidth=lw,
            linestyle=(0, (4, 2)), zorder=4)
    if band:
        ax.fill_between(f.date, f[col + "_q16"], f[col + "_q84"], color=color, alpha=0.18, linewidth=0, zorder=2)


def _forecast_region(ax, d):
    f = d[d.forecast == 1].date
    bg.add_band(ax, f.min() - pd.Timedelta(days=45), f.max() + pd.Timedelta(days=45), "Forecast")


@chart("var_inflation")
def var_inflation(mode="slide", figsize=None):
    d = _forecast()
    d = d[d.date >= "2023-07-01"]   # three years of history leaves room for the forecast
    P = bg.P
    labels = ["CPI total", "CPI-trim", "BoC July MPR", "68% band"]
    cv = bg.make_canvas(
        title="Headline stays above target; core is already at 2%", mode=mode, figsize=figsize,
        subtitle="Year-over-year %, quarterly. Dashed: SBVAR forecast (median).",
        source=SOURCE, notes="Bands: 68% posterior interval.", legend_labels=labels)
    ax = cv.axes[0]
    lw = bg.line_width(mode)
    _forecast_region(ax, d)
    _history_and_forecast(ax, d, "cpi_total", P["primary"], lw)
    _history_and_forecast(ax, d, "cpi_trim", P["accent"], lw)
    m = d.dropna(subset=["boc_mpr_cpi_total"])
    m = m[m.forecast == 1]
    ax.plot(m.date, m.boc_mpr_cpi_total, color=P["series"][2], linewidth=lw * 0.8, linestyle=(0, (1, 1.5)), marker="o",
            markersize=4 * cv.scale, zorder=3)
    ax.axhline(2, color=bg.N("zero_line"), linewidth=1.1, linestyle=(0, (4, 3)), zorder=1.5)
    ax.yaxis.set_major_formatter(bg.fmt("{x:.1f}%"))
    ax.set_ylim(1.0, 4.5)
    bg.style_axes(ax, "y")
    bg.date_ticks(ax, d.date, 12)
    handles = [_line(P["primary"]), _line(P["accent"]),
               Line2D([0], [0], color=P["series"][2], linewidth=2, linestyle=(0, (1, 1.5)), marker="o", markersize=5),
               Patch(color=P["primary"], alpha=0.18, linewidth=0)]
    return bg.finish(cv, handles, labels)


@chart("var_policy_rate")
def var_policy_rate(mode="slide", figsize=None):
    d = _forecast()
    d = d[d.date >= "2023-07-01"]
    P = bg.P
    cv = bg.make_canvas(
        title="The model expects the Bank to hold", mode=mode, figsize=figsize,
        subtitle="Policy rate, %, quarterly average. Dashed: SBVAR forecast (median).",
        source=SOURCE, notes="The rate follows the Bank's estimated past behaviour.",
        legend_labels=["Policy rate", "68% band"])
    ax = cv.axes[0]
    lw = bg.line_width(mode)
    _forecast_region(ax, d)
    _history_and_forecast(ax, d, "policy_rate", P["primary"], lw)
    ax.yaxis.set_major_formatter(bg.fmt("{x:.1f}%"))
    ax.set_ylim(0, 5.5)
    bg.style_axes(ax, "y")
    bg.date_ticks(ax, d.date, 12)
    return bg.finish(cv, [_line(P["primary"]), Patch(color=P["primary"], alpha=0.18, linewidth=0)],
                     ["Policy rate", "68% band"])


@chart("var_policy_paths")
def var_policy_paths(mode="slide", figsize=None):
    d = _paths()
    d = d[d.date >= "2025-07-01"]   # a year of history, so the small gaps between paths stay visible
    P = bg.P
    colors = {"hold": P["ink"], "hike now": P["series"][2], "hold, hike in 2026Q4": P["accent"],
              "hold, hike in 2027Q1": P["series"][4]}
    labels = [lab for _, lab in PATHS]
    cv = bg.make_canvas(
        title="Waiting a quarter or two to hike barely changes the inflation outlook", mode=mode, figsize=figsize,
        subtitle="Policy rate (top) and CPI total inflation (bottom), %, under four policy-rate paths.",
        source=SOURCE + " Team calculations.",
        notes="Each path is imposed with a sequence of monetary policy shocks (conditional forecast; Waggoner and "
              "Zha 1999, Leeper and Zha 2003). Posterior medians. Inflation axis zoomed.",
        nrows=2, height_ratios=[1, 1.6], hspace=0.12, legend_labels=labels)
    top, bot = cv.axes
    lw = bg.line_width(mode)
    hist = d[d.path == "history"]
    for ax, col in ((top, "policy_rate"), (bot, "cpi_total")):
        ax.plot(hist.date, hist[col], color=bg.N("muted"), linewidth=lw * 0.8, zorder=3)
        for key, _ in PATHS:   # hold first, underneath, so the hike paths stay visible where they meet it
            p = d[d.path == key]
            ax.plot(pd.concat([hist.date.tail(1), p.date]), pd.concat([hist[col].tail(1), p[col]]),
                    color=colors[key], linewidth=lw * (1.6 if key == "hold" else 1.0), zorder=4)
        f = d[d.path == "hold"].date
        bg.add_band(ax, f.min() - pd.Timedelta(days=45), f.max() + pd.Timedelta(days=45),
                    "Forecast" if ax is top else "")
        bg.style_axes(ax, "y")
        bg.date_ticks(ax, d.date, 12)
    top.set_ylim(2.1, 2.8)
    top.yaxis.set_major_formatter(bg.fmt("{x:.2f}%"))
    top.tick_params(axis="x", labelbottom=False)
    bot.set_ylim(1.9, 3.2)
    bot.axhline(2, color=bg.N("zero_line"), linewidth=1.1, linestyle=(0, (4, 3)), zorder=1.5)
    bot.yaxis.set_major_formatter(bg.fmt("{x:.1f}%"))
    return bg.finish(cv, [_line(colors[k]) for k, _ in PATHS], labels)


@facts
def var_numbers():
    d = _forecast().set_index("date")
    f = d[d.forecast == 1]
    q = lambda s: pd.Timestamp(s)  # noqa: E731
    p = _paths()
    cpi = p.pivot(index="date", columns="path", values="cpi_total")
    rate = p.pivot(index="date", columns="path", values="policy_rate")
    gap = cpi[["hold, hike in 2026Q4", "hold, hike in 2027Q1"]].sub(cpi["hike now"], axis=0)
    trim_h1 = f.loc[:q("2027-04-01"), "cpi_trim"]
    return dict(
        var_cpi_2026q4=f.loc[q("2026-10-01"), "cpi_total"], var_cpi_2027q2=f.loc[q("2027-04-01"), "cpi_total"],
        var_cpi_2027q4=f.loc[q("2027-10-01"), "cpi_total"], var_mpr_2027q4=f.loc[q("2027-10-01"), "boc_mpr_cpi_total"],
        var_trim_now=d[d.forecast == 0].cpi_trim.iloc[-1], var_trim_lo=trim_h1.min(), var_trim_hi=trim_h1.max(),
        var_rate_lo=f.policy_rate.min(), var_rate_hi=f.policy_rate.max(),
        var_rate_now=rate["history"].dropna().iloc[-1],
        var_path_now_2027q4=cpi.loc[q("2027-10-01"), "hike now"], var_path_q4_2027q4=cpi.loc[q("2027-10-01"), "hold, hike in 2026Q4"],
        var_path_q1_2027q4=cpi.loc[q("2027-10-01"), "hold, hike in 2027Q1"], var_path_hold_2027q4=cpi.loc[q("2027-10-01"), "hold"],
        var_wait_max=gap.max().max(),
        var_hold_gap_2027q4=cpi.loc[q("2027-10-01"), "hold"] - cpi.loc[q("2027-10-01"), "hike now"],
    )
