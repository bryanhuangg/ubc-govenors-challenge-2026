"""Build quarterly US and Canada datasets for the Beaudry-Carter-Lahiri (2026, Sec. 7) residual test.

US:     Michigan 1y expectations (MICH), Dallas Fed trimmed-mean PCE 12m, CPI 12m, JOLTS openings / unemployed (V/U),
        unemployment gap (UNRATE - CBO NROU), fed funds.
Canada: BOS firms' 2-year expectations (distribution -> implied mean, share above 3%), CSCE households 1y/5y,
        CPI-trim and total CPI (y/y), V/U (BoC staff note 1993Q1-2023Q2 spliced with StatCan JVWS / LFS),
        unemployment rate, BOS labour-shortage share.
All series are quarterly averages. Run from this folder: python build_data.py
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).parent / "data"
OUT = Path(__file__).parent / "out"


def fred(s):
    d = pd.read_csv(D / f"fred_{s}.csv")
    d.columns = ["date", s]
    d["date"] = pd.to_datetime(d["date"])
    d[s] = pd.to_numeric(d[s], errors="coerce")
    return d.set_index("date")[s]


def valet(f):
    o = [x for x in json.load(open(D / f))["observations"] if "d" in x]
    d = pd.DataFrame([{"date": x["d"], **{k: v.get("v") for k, v in x.items() if k != "d"}} for x in o])
    d["date"] = pd.to_datetime(d["date"])
    return d.set_index("date").apply(pd.to_numeric, errors="coerce")


def q(s):
    return s.resample("QS").mean()


# ---------------- US ----------------
us = pd.DataFrame({
    "exp_mich": q(fred("MICH")),
    "exp_clev": q(fred("EXPINF1YR")),
    "trim": q(fred("PCETRIM12M159SFRBDAL")),
    "cpi": q(fred("CPIAUCSL").pct_change(12) * 100),
    "vu": q(fred("JTSJOL")) / q(fred("UNEMPLOY")),
    "ugap": q(fred("UNRATE")) - q(fred("NROU")),
    "ffr": q(fred("FEDFUNDS")),
})
us = us.loc["1978":"2026-09-30"]
us.to_csv(OUT / "us_quarterly.csv", float_format="%.4f")

# ---------------- Canada ----------------
bos = valet("boc_bos.json")
dist = bos[["BELOW1", "ONETWO", "TWOTHREE", "ABOVE3"]].copy()
dist["BELOW1"] = dist["BELOW1"].fillna(0).where(dist["ABOVE3"].notna())   # Q3 2026 leaves 'below 1' blank (0 firms)
answered = dist.sum(axis=1)
mid = {"BELOW1": 0.5, "ONETWO": 1.5, "TWOTHREE": 2.5, "ABOVE3": 3.5}
bos_mean = sum(dist[c] * m for c, m in mid.items()) / answered
bos_above3 = dist["ABOVE3"] / answered * 100

ces = valet("boc_ces.json")
cpi = valet("boc_cpi.json")
vu_staff = valet("boc_vu.json")["SAN_BOUN20240501_C2_S1"]

st = json.load(open(D / "statcan.json"))
sc = {}
for o in st:
    pts = o["object"]["vectorDataPoint"]
    sc[o["object"]["vectorId"]] = pd.Series({pd.Timestamp(p["refPer"]): p["value"] for p in pts}, dtype=float)
vac = q(sc[1212389364])                 # job vacancies, persons (JVWS, not SA; quarterly mean removes seasonality only partly)
unemp = q(sc[2062814]) * 1000            # LFS unemployed, persons, SA
urate = q(sc[2062815])
vu_jvws = vac / unemp
# JVWS vacancies are not seasonally adjusted: remove quarter-of-year factors estimated outside 2020-21
lv = np.log(vu_jvws.dropna())
clean = lv[(lv.index.year < 2020) | (lv.index.year > 2021)]
fac = (clean - clean.rolling(4, center=True).mean()).groupby(clean.index.quarter).mean()
fac = fac - fac.mean()
vu_jvws = np.exp(lv - lv.index.quarter.map(fac).values)
# splice: scale JVWS ratio to staff-note level over the overlap, use staff note up to its end, JVWS after
ov = pd.concat([vu_staff, vu_jvws], axis=1, keys=["staff", "jvws"], sort=True).dropna()
ov = ov[ov.index < "2020-01-01"] if len(ov[ov.index < "2020-01-01"]) >= 8 else ov
ratio = (ov["staff"] / ov["jvws"]).mean()
vu = vu_staff.copy()
after = vu_jvws[vu_jvws.index > vu_staff.dropna().index.max()] * ratio
vu = pd.concat([vu.dropna(), after]).sort_index()

ca = pd.DataFrame({
    "exp_bos_mean": bos_mean,          # firms, 2y ahead, implied mean from the 4 bins (bin midpoints, 'above 3' = 3.5)
    "exp_bos_above3": bos_above3,      # share of answering firms expecting above 3%
    "exp_csce_1y": ces["CES_C1_SHORT_TERM"],
    "exp_csce_5y": ces["CES_C1_LONG_TERM"],
    "csce_perceived": ces["CES_C1_PERCEPTIONS"],
    "trim": q(cpi["CPI_TRIM"]),
    "cpi": q(cpi["STATIC_TOTALCPICHANGE"]),
    "vu": vu,
    "urate": urate,
    "labshort": bos["LABSHORTYES"],
})
ca = ca.loc["1995":"2026-09-30"]
ca.to_csv(OUT / "ca_quarterly.csv", float_format="%.4f")
print("splice ratio staff/jvws over", len(ov), "quarters:", round(ratio, 3))
print(ca.tail(12).round(2).to_string())
print(us.tail(6).round(2).to_string())
