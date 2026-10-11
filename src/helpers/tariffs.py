"""Exact six-group accounting for the frozen US Census HS2 trade snapshot.

ETR is calculated duties / imports for consumption, percent, US imports
from Canada. It is not Canada's import tariff or a statutory rate. No
causal inference or data downloading here.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def sector(chapter: str) -> str:
    code = int(chapter)
    return ("Energy (HS27)" if code==27 else "Iron and steel (HS72-73)" if code in (72,73)
            else "Aluminium (HS76)" if code==76 else "Vehicles (HS87)" if code==87
            else "Wood (HS44)" if code==44 else "Other chapters")


def aggregate(chapters: pd.DataFrame) -> pd.DataFrame:
    """Non-overlapping groups; ratios of sums, never averages of rates."""
    if chapters.duplicated(["period","hs2"]).any():
        raise ValueError("duplicate period x HS chapter")
    if chapters[["imports_usd","duties_usd"]].isna().any().any() or (chapters[["imports_usd","duties_usd"]]<0).any().any():
        raise ValueError("trade amounts must be present and nonnegative")
    if not chapters.groupby("period")["complete_quarter"].nunique().eq(1).all():
        raise ValueError("mixed period coverage within a period")
    c = chapters.copy(); c["group"] = c.hs2.map(sector)
    a = c.groupby(["period","complete_quarter","group"],as_index=False)[["imports_usd","duties_usd"]].sum()
    totals = a.groupby("period")["imports_usd"].transform("sum")
    if (a.imports_usd<=0).any(): raise ValueError("sector imports must be positive")
    a["share_pct"] = a.imports_usd/totals*100
    a["etr_pct"] = a.duties_usd/a.imports_usd*100
    a["contribution_pp"] = a.duties_usd/totals*100
    check = a.groupby("period")[["imports_usd","duties_usd"]].sum()
    pd.testing.assert_frame_equal(check,chapters.groupby("period")[["imports_usd","duties_usd"]].sum())
    return a


def comparison(groups: pd.DataFrame, reference: str = "2025Q1") -> pd.DataFrame:
    """Observed ETR, fixed six-group weights and non-energy ETR."""
    ref = groups.loc[groups.period==reference].set_index("group").share_pct/100
    if ref.empty: raise ValueError("reference period not present")
    rows = []
    for period,a in groups.groupby("period",sort=False):
        if set(a.group)!=set(ref.index): raise ValueError("sector coverage changed")
        nonenergy = a[a.group!="Energy (HS27)"]
        rows.append(dict(period=period,complete_quarter=int(a.complete_quarter.iloc[0]),
                         observed_etr_pct=100*a.duties_usd.sum()/a.imports_usd.sum(),
                         fixed_weight_etr_pct=float((a.set_index("group").etr_pct*ref).sum()),
                         nonenergy_etr_pct=100*nonenergy.duties_usd.sum()/nonenergy.imports_usd.sum()))
    return pd.DataFrame(rows)


def decompose(groups: pd.DataFrame, before: str, after: str) -> pd.DataFrame:
    """Symmetric accounting identity; neither term is a causal policy effect."""
    a = groups[groups.period==before].set_index("group")
    b = groups[groups.period==after].set_index("group").reindex(a.index)
    if a.empty or b.isna().any().any(): raise ValueError("incomplete comparison")
    within = (a.share_pct+b.share_pct)/200*(b.etr_pct-a.etr_pct)
    mix = (a.etr_pct+b.etr_pct)/200*(b.share_pct-a.share_pct)
    result = pd.DataFrame(dict(within_group_etr_pp=within,group_mix_pp=mix,total_pp=within+mix))
    total_change = 100*b.duties_usd.sum()/b.imports_usd.sum()-100*a.duties_usd.sum()/a.imports_usd.sum()
    np.testing.assert_allclose(result.total_pp.sum(),total_change,rtol=0,atol=1e-10)
    return result
