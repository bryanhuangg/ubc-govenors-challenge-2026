"""Build the CSVs behind the housing slide (slide 14 of the final deck, owner Yash). Writes into ../data/.

Sources (Statistics Canada Web Data Service, no key needed):
    CPI, Table 18-10-0004-01, Canada, not seasonally adjusted, 2002 = 100:
        Shelter (v41691050), Rent (v41691052), Mortgage interest cost (v41691056),
        Homeowners' replacement cost (v41691057)  -> 12-month % change
    Housing starts, CMHC, all areas, Canada, SAAR, Table 34-10-0158-01 (v52300157), thousands of units
Run: python prep/build_housing_data.py   (needs curl on the PATH and pandas)
"""
import json
import subprocess
from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "data"
WDS = "https://www150.statcan.gc.ca/t1/wds/rest/getDataFromCubePidCoordAndLatestNPeriods"


def wds(pid, coord, n):
    body = json.dumps([{"productId": pid, "coordinate": coord, "latestN": n}])
    r = subprocess.run(["curl", "-s", "-X", "POST", "-H", "Content-Type: application/json", "-d", body, WDS],
                       capture_output=True, text=True, check=True).stdout
    pts = json.loads(r)[0]["object"]["vectorDataPoint"]
    s = pd.Series({pd.Timestamp(p["refPer"]): p["value"] for p in pts}).sort_index()
    return s.astype(float)


cpi = pd.DataFrame({name: wds(18100004, f"2.{m}.0.0.0.0.0.0.0.0", 120)
                    for name, m in [("shelter", 79), ("rent", 81), ("mortgage_interest", 85), ("replacement_cost", 86)]})
yoy = (100 * cpi.pct_change(12)).dropna().round(2)
yoy.index.name = "date"
yoy.to_csv(OUT / "housing_cpi.csv")

starts = wds(34100158, "1.0.0.0.0.0.0.0.0.0", 600).rename("starts").to_frame()
starts["starts_6m"] = starts.starts.rolling(6).mean()
starts = starts.loc["2000":].round(1)
starts.index.name = "date"
starts.to_csv(OUT / "housing_starts.csv")
print(yoy.tail(3)); print(starts.tail(3))
