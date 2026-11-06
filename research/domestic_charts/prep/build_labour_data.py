"""Build the CSVs behind slides 15 and 16, labour market and slack (writes into ../data/).

Inputs (paths as arguments): LFS duration extract (14-10-0342-01, Canada, 15+, SA), LFS WDS json (14-10-0287-01),
productivity EDA eda.json, LFS wages WDS json (14-10-0063-01, v2132579: Canada, average hourly wage, all employees,
unadjusted). CPI comes from the EDA's raw Valet downloads next to eda.json.
Run: python prep/build_labour_data.py <canada_sa.csv> <lfs.json> <eda.json> <wages.json>
"""
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd

dur_csv, lfs_json, eda_json, wages_json = sys.argv[1:5]
OUT = Path(__file__).resolve().parents[1] / "data"

# ---- LFS headline series
names = {2062815: "unemp", 2062810: "lf", 2062811: "emp", 2062809: "pop", 2062950: "unemp_2554"}
lfs = pd.DataFrame({names[r["object"]["vectorId"]]: pd.Series({pd.Timestamp(p["refPer"]): p["value"]
                    for p in r["object"]["vectorDataPoint"]}) for r in json.load(open(lfs_json))})

# ---- Duration of unemployment -> Shimer (2012) job-finding and separation rates
d = pd.read_csv(dur_csv, header=None, usecols=[0, 3, 14], names=["date", "dur", "v"])
d["date"] = pd.to_datetime(d["date"])
d = d.pivot(index="date", columns="dur", values="v")
U, Us = d["Total unemployed, all weeks"], d["1 to 4 weeks"]          # thousands
E = lfs["emp"].reindex(U.index)
F = 1 - (U.shift(-1) - Us.shift(-1)) / U                             # monthly job-finding probability
f = -np.log(1 - F)                                                   # continuous-time hazard
# separation hazard s solves U' = (1-e^{-(f+s)}) s/(f+s) L + e^{-(f+s)} U   (Shimer 2012, eq. 2)
L = U + E
def solve_s(i):
    if pd.isna(f.iloc[i]) or i + 1 >= len(U): return np.nan
    lo, hi = 1e-6, 0.2
    for _ in range(60):
        s = (lo + hi) / 2; x = f.iloc[i] + s
        pred = (1 - np.exp(-x)) * s / x * L.iloc[i] + np.exp(-x) * U.iloc[i]
        lo, hi = (s, hi) if pred < U.iloc[i + 1] else (lo, s)
    return s
s = pd.Series([solve_s(i) for i in range(len(U))], index=U.index)
flows = pd.DataFrame({"job_finding": 100 * (1 - np.exp(-f)), "separation": 100 * (1 - np.exp(-s)),
                      "lt_share": d["Percentage unemployed 27 weeks or more"]})
flows = flows.rolling(12).mean().dropna()                            # 12-month average: LFS flows are noisy
flows.index.name = "date"
flows.loc["2000":].round(3).to_csv(OUT / "lfs_flows.csv")

# ---- Unemployment rate and labour supply vs demand
lab = lfs.loc["2015":, ["unemp", "unemp_2554"]].copy()
base = lfs.loc["2022-07-01"]
lab["lf_idx"] = 100 * lfs["lf"] / base["lf"]; lab["emp_idx"] = 100 * lfs["emp"] / base["emp"]
lab.index.name = "date"; lab.round(3).to_csv(OUT / "lfs_headline.csv")

# ---- Slack and productivity from the EDA
eda = json.load(open(eda_json)); V = eda["variables"]
ser = lambda pairs: pd.Series({pd.Timestamp(a): b for a, b in pairs}).sort_index()
gap = pd.DataFrame({"gap_mpr": ser(V["gap_mpr"]["s"]), "gap_emvf": ser(V["gap_emvf"]["s"]),
                    "gap_if": ser(V["gap_if"]["s"])}).loc["2015":]
gap.index.name = "date"; gap.round(3).to_csv(OUT / "slack_gap.csv")

# ---- Wages vs prices (slide 14): LFS average hourly wage growth (y/y, 3-month average: unadjusted and noisy) and CPI
w = json.load(open(wages_json))[0]["object"]["vectorDataPoint"]
w = pd.Series({pd.Timestamp(p["refPer"]): p["value"] for p in w}).sort_index()
raw = Path(eda_json).resolve().parents[1] / "raw"
def valet(name, key):
    d = json.load(open(raw / f"valet_{name}.json"))
    return pd.Series({pd.Timestamp(o["d"]): float(o[key]["v"]) for o in d["observations"] if key in o}).sort_index()
wp = pd.DataFrame({"cpi": valet("STATIC_TOTALCPICHANGE", "STATIC_TOTALCPICHANGE"), "cpi_trim": valet("CPI_TRIM", "CPI_TRIM"),
                   "lfs_wage": 100 * (w / w.shift(12) - 1)})
wp["lfs_wage_3m"] = wp.lfs_wage.rolling(3).mean()
wp.index.name = "date"
wp.loc["2022":].round(2).to_csv(OUT / "wages_prices.csv")

# ---- The growth that holds unemployment steady (speed_limit.csv) is built by build_speed_limit.py, and the
# slack checks (slack_checks.csv) by build_slack_checks.py.

# ---- Productivity
pt = eda["charts"]["prod_trend"]
prod = pd.DataFrame({"lp": ser(pt["lp"]), "trend": ser(pt["trend"]), "ulc": ser(V["ulc"]["s"]),
                     "comp": ser(V["comp"]["s"]), "lp_yoy": ser(V["lp"]["s"])}).loc["2010":]
prod.index.name = "date"; prod.round(3).to_csv(OUT / "productivity.csv")

print(flows.tail(3).round(2)); print(flows.loc["2015":"2019"].mean().round(2), flows.loc["2022"].mean().round(2))
print(lab.tail(2).round(1)); print(gap.dropna(how="all").tail(2)); print(prod.dropna(how="all").tail(2))
