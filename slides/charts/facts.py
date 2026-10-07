"""Numbers quoted in slide text, computed from the data so the text can never drift from the charts.

In content/deck.toml write e.g.  text = "Brent peaked at ${brent_peak:.0f} on {brent_peak_date}."
Dates are returned already formatted; values are numbers, so format specs like :.0f or :.0% work.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from boc_deck import facts, table

DATA = Path(__file__).resolve().parents[1] / "data"


def _d(ts, year=True):
    return f"{ts.day} {ts:%b %Y}" if year else f"{ts.day} {ts:%b}"


@facts
def oil_and_prices():
    oil = pd.read_csv(DATA / "oil_prices_daily.csv", parse_dates=["date"]).dropna(subset=["brent"])
    pre = oil[oil.date <= "2026-02-28"].iloc[-1]
    post = oil[oil.date > "2026-02-28"]
    peak = post.loc[post.brent.idxmax()]
    window = oil[(oil.date >= peak.date) & (oil.date <= "2026-07-08")]
    low = window.loc[window.brent.idxmin()]
    last = oil.iloc[-1]
    ff = pd.read_csv(DATA / "fuel_freight_monthly.csv", parse_dates=["date"])
    f = ff.dropna(subset=["diesel_yoy"]).iloc[-1]
    trk = ff.dropna(subset=["trucking_yoy"]).iloc[-1]
    cpi = pd.read_csv(DATA / "cpi_class_contrib.csv", parse_dates=["date"]).iloc[-1]
    return dict(
        brent_pre=pre.brent, brent_pre_date=_d(pre.date, False),
        brent_peak=peak.brent, brent_peak_date=_d(peak.date), brent_vs_pre_peak=peak.brent / pre.brent - 1,
        brent_low=low.brent, brent_low_date=_d(low.date, False),
        brent_last=last.brent, brent_last_date=_d(last.date), brent_vs_pre_last=last.brent / pre.brent - 1,
        diesel_yoy=f.diesel_yoy, jet_yoy=f.jet_yoy, fuel_date=f"{f.date:%b %Y}",
        trucking_yoy=trk.trucking_yoy, trucking_date=f"{trk.date:%b %Y}",
        cpi_headline=cpi.headline, cpi_high=cpi.high, cpi_date=f"{cpi.date:%B %Y}", cpi_date_short=f"{cpi.date:%b %Y}",
    )


@table("passthrough_top")
def passthrough_top():
    pt = pd.read_csv(DATA / "passthrough_sensitivity.csv")
    vals = pt.full.fillna(pt.partial)
    kind = np.where(pt.full.notna(), "Full pass-through", "Partial pass-through")
    return [["Industry", "Pass-through ratio", "Type"]] + [[pt.label[i], f"{vals[i]:.2f}", kind[i]] for i in range(7)]
