"""Slide 17 (owner Yash): inflation expectations through the Beaudry-Carter-Lahiri model (IMF WP/26/97, 2026).

Data in data/ is written by ../prep/build_expect_model_data.py from research/expectations_model/out (see its README):
    expect_residuals.csv     BOS firms' 2-year expected inflation (implied mean of the four answer bins), the value
                             predicted by a regression on lagged CPI-trim and lagged V/U (2001 Q2 to 2026 Q3, OLS),
                             and the residuals of three specifications (CPI-trim, headline CPI, fitted pre-2020)
    expect_pivot_policy.csv  the model's optimal policy stance by past overheating x (value function iteration,
                             paper calibration: beta 0.995, mu 1, lambda 0.092, k 2, sigma 0.96)
"""
from pathlib import Path

import matplotlib.dates as mdates
import numpy as np
import pandas as pd

import boc_deck.graphs as bg
from boc_deck import chart, facts

DATA = Path(__file__).resolve().parents[1] / "data"
START = "2015-01-01"
LAM = 0.092                        # Phillips-curve slope in the model
X_NOW = 1.1 + LAM * (-0.75)        # Sept 2026: CPI 3.1% (gap 1.1), slack -0.75% (October MPR Q3 midpoint)
X_YE = 1.5 + LAM * (-0.75)         # end-2026 on the October MPR path: CPI about 3.5% (gap 1.5), same slack
TEAL, RED, GREY = bg.P["series"][0], bg.P["series"][2], bg.P["series"][3]
PALE = "#9DC3D2"                   # teal, lightened: history; 2026 quarters in full red


def _res():
    d = pd.read_csv(DATA / "expect_residuals.csv", parse_dates=["date"])
    return d


def _pol():
    return pd.read_csv(DATA / "expect_pivot_policy.csv")


def _threshold(p):
    i = int(np.argmax(np.diff(p.stance.to_numpy())))
    return float((p.x[i] + p.x[i + 1]) / 2), float(p.stance[i]), float(p.stance[i + 1])


@chart("expect_residual")
def expect_residual(mode="slide", figsize=None):
    full = _res()
    d = full[full.date >= START].reset_index(drop=True)
    cv = bg.make_canvas(
        title="Firms expect more inflation than inflation and slack explain",
        subtitle="Firms' expected inflation minus what past inflation and slack predict, percentage points.",
        source="Source: Bank of Canada (Business Outlook Survey); Statistics Canada; team calculations.",
        notes="", mode=mode, figsize=figsize)
    ax = cv.axes[0]
    colors = [RED if t >= pd.Timestamp("2026-01-01") else PALE for t in d.date]
    ax.bar(d.date + pd.Timedelta(days=45), d.resid_trim, width=72, color=colors, zorder=3, linewidth=0)
    bg.style_axes(ax, "y", zero_line=True)
    ax.set_ylim(-0.85, 1.05)
    ax.set_yticks([-0.5, 0, 0.5, 1.0])
    ax.set_yticklabels(["−0.5", "0", "+0.5", "+1.0"])
    ax.xaxis.set_major_locator(mdates.YearLocator(1))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.set_xlim(pd.Timestamp("2014-11-01"), pd.Timestamp("2027-03-01"))
    ax.set_xticks([pd.Timestamp(f"{y}-01-01") for y in range(2015, 2027, 2)])
    ax.tick_params(axis="x", length=0)
    fs = bg.F("annotation")
    last = d.iloc[-1]
    ax.annotate(f"+{last.resid_trim:.1f}: largest\nsince 2001", (last.date + pd.Timedelta(days=45), last.resid_trim),
                xytext=(-12, 0), textcoords="offset points", ha="right", va="center", fontsize=fs * 1.15,
                fontweight="bold", color=RED, linespacing=1.1)
    return bg.finish(cv)


@chart("expect_pivot")
def expect_pivot(mode="slide", figsize=None):
    p = _pol()
    p = p[p.x <= 8.0]
    thr, lo, hi = _threshold(_pol())
    cv = bg.make_canvas(
        title="The model: respond mildly until overheating nears 4, then decisively",
        subtitle="Best policy response by last year's overheating, Beaudry-Carter-Lahiri model.",
        source="Source: Beaudry, Carter and Lahiri (2026); team calculations.",
        notes="", mode=mode, figsize=figsize, xlabel=True)
    ax = cv.axes[0]
    ax.plot(p.x, p.stance, color=TEAL, linewidth=bg.line_width(mode) * 1.2, zorder=4, solid_capstyle="round")
    bg.style_axes(ax, "y", zero_line=False)
    ax.set_xlim(0, 8)
    ax.set_ylim(0, 1.0)
    ax.set_yticks([])
    ax.set_xticks(range(0, 9))
    ax.xaxis.set_major_formatter(bg.fmt("{x:.0f}"))
    ax.set_xlabel("Overheating, percentage points", labelpad=6)
    ax.set_ylabel("Policy response", labelpad=8)
    fs = bg.F("annotation") * 1.1
    ax.axvline(thr, color=bg.N("zero_line"), linewidth=1.1, linestyle=(0, (4, 3)), zorder=3)
    ax.text(thr * 0.55, 0.22, "Mild", ha="center", va="bottom", fontsize=fs, color=bg.N("muted"), style="italic")
    ax.text(thr + 1.7, 0.86, "Decisive", ha="center", va="bottom", fontsize=fs, color=bg.N("muted"), style="italic")
    ax.text(thr + 0.12, 0.05, f"Pivot ≈{thr:.1f}", ha="left", va="bottom", fontsize=fs, fontweight="bold", color=TEAL)
    y_now = float(np.interp(X_NOW, p.x, p.stance))
    ax.plot([X_NOW], [y_now], marker="o", markersize=9, color=RED, markeredgecolor="white", markeredgewidth=1.6,
            zorder=6)
    ax.annotate(f"Canada ≈{X_NOW:.1f}", (X_NOW, y_now), xytext=(0, 34), textcoords="offset points", ha="center",
                va="bottom", fontsize=fs, fontweight="bold", color=RED,
                arrowprops=dict(arrowstyle="-", color=RED, linewidth=0.8))
    return bg.finish(cv)


@facts
def expectations_model():
    full = _res()
    sd = float(full.resid_trim.std())
    last, prev = full.iloc[-1], full.iloc[-2]
    thr, lo, hi = _threshold(_pol())
    return dict(res_last=last.resid_trim, res_prev=prev.resid_trim, res_sd=sd, res_z=last.resid_trim / sd,
                res_cpi_last=last.resid_cpi, res_pre_last=last.resid_pre2020,
                firm_exp=last.expected, firm_pred=last.predicted, x_now=X_NOW, x_ye=X_YE, pivot_x=thr,
                res_n=len(full), res_rank=int((full.resid_trim >= last.resid_trim).sum()))
