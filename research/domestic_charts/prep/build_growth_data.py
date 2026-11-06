"""Quarterly real GDP growth for slide 15's right chart (writes ../data/gdp_quarterly.csv).

Actuals: Statistics Canada Table 36-10-0104-01, real GDP at market prices, chained 2017 dollars, SAAR (v62305752),
q/q annualized. Bank of Canada October 2026 MPR: 2026 Q3 about 2% (estimate) and Q4 0.8% (forecast), typed in.
Run: python prep/build_growth_data.py
"""
import json, subprocess
from pathlib import Path
import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "data"
body = json.dumps([{"vectorId": 62305752, "latestN": 12}])
r = subprocess.run(["curl", "-s", "-X", "POST", "-H", "Content-Type: application/json", "-d", body,
                    "https://www150.statcan.gc.ca/t1/wds/rest/getDataFromVectorsAndLatestNPeriods"],
                   capture_output=True, text=True, check=True).stdout
pts = json.loads(r)[0]["object"]["vectorDataPoint"]
gdp = pd.Series({pd.Timestamp(p["refPer"]): float(p["value"]) for p in pts}).sort_index()
g = (100 * ((gdp / gdp.shift(1)) ** 4 - 1)).dropna().round(1).rename("growth").to_frame()
g["kind"] = "actual"
for d, v, k in (("2026-07-01", 2.0, "bank_estimate"), ("2026-10-01", 0.8, "bank_forecast")):
    if pd.Timestamp(d) not in g.index:
        g.loc[pd.Timestamp(d)] = [v, k]
g = g.sort_index().loc["2025":]
g.index.name = "date"
g.to_csv(OUT / "gdp_quarterly.csv")
print(g)
