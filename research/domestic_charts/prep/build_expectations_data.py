"""Write the CSVs behind slides 17 and 18 (inflation expectations) from the Bank of Canada Valet API.

Run: python prep/build_expectations_data.py      (writes data/expect_*.csv; needs internet)

Sources (all Valet, https://www.bankofcanada.ca/valet):
    BOS_<latest>      Business Outlook Survey chart data. Chart 13: Business Leaders' Pulse (BLP) 1-, 2- and
                      5-year-ahead inflation expectations (monthly) and BOS expectations over the next 2 years.
    BOS_CHART_9       BOS: share of firms by expected inflation over the next 2 years (quarterly).
    CES_C1            Canadian Survey of Consumer Expectations (CSCE): perceived inflation, 1-, 2-, 5-year-ahead
                      expectations (quarterly; Valet dates the survey by the first day of its quarter).
    CES_C2_DEMOGRAPHICS  CSCE: uncertainty around 1-, 2-, 5-year-ahead expectations.
    BD.CDN.LONG.DQ.YLD   Long-term Government of Canada benchmark bond yield (daily).
    BD.CDN.RRB.DQ.YLD    Real return bond yield (daily). Breakeven = nominal minus real.

When the Q3 BOS and CSCE come out (October 19, 2026), set BOS_GROUP below to BOS_2026Q3 and rerun.
"""
import json
import subprocess
from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "data"
BOS_GROUP = "BOS_2026Q3"
VALET = "https://www.bankofcanada.ca/valet/observations"


def get(path):
    # curl rather than urllib: it uses the system certificate store, which python.org builds on macOS do not
    raw = subprocess.run(["curl", "-sf", "-m", "60", f"{VALET}/{path}"], capture_output=True, check=True).stdout
    return json.loads(raw)["observations"]


def frame(obs, cols):
    """Valet observations -> DataFrame with a date column and the requested series (renamed)."""
    rows = [{"date": o["d"], **{new: o.get(old, {}).get("v") for old, new in cols.items()}} for o in obs
            if "d" in o]   # skip category rows (charts by sector etc.)
    d = pd.DataFrame(rows)
    d["date"] = pd.to_datetime(d["date"])
    for c in cols.values():
        d[c] = pd.to_numeric(d[c])
    return d.dropna(how="all", subset=list(cols.values()))


# Firms: BLP monthly 1/2/5-year and BOS 2-year (quarterly, on the BOS fieldwork month)
c = f"{BOS_GROUP}_C13_"
firms = frame(get(f"group/{BOS_GROUP}/json"),
              {c + "S1": "blp_1y", c + "S2": "blp_2y", c + "S3": "blp_5y", c + "S4": "bos_2y"})

# Consumers: CSCE quarterly. Valet's date is the quarter start; the survey is fielded in its middle month.
cons = frame(get("group/CES_C1/json"), {"CES_C1_PERCEPTIONS": "csce_perceived", "CES_C1_SHORT_TERM": "csce_1y",
                                         "CES_C1_MID_TERM": "csce_2y", "CES_C1_LONG_TERM": "csce_5y"})
unc = frame(get("group/CES_C2_DEMOGRAPHICS/json"), {"CES_C2_UNCERTAINTY_SHORT_TERM": "csce_unc_1y",
                                                    "CES_C2_UNCERTAINTY_MID_TERM": "csce_unc_2y",
                                                    "CES_C2_UNCERTAINTY_LONG_TERM_REG": "csce_unc_5y"})
cons = cons.merge(unc, on="date", how="left")
cons["date"] = cons["date"] + pd.DateOffset(months=1)

expect = firms.merge(cons, on="date", how="outer").sort_values("date")
expect.to_csv(OUT / "expect_surveys.csv", index=False, float_format="%.2f")

# BOS: distribution of firms' 2-year expectations (shares of firms, %)
dist = frame(get("group/BOS_CHART_9/json"), {"BELOW1": "below_1", "ONETWO": "one_two", "TWOTHREE": "two_three",
                                             "ABOVE3": "above_3", "INFLNA": "no_response"})
dist.to_csv(OUT / "expect_bos_dist.csv", index=False, float_format="%.0f")

# Market: long-bond breakeven inflation, daily
q = "?start_date=2019-01-01"
nom = frame(get(f"BD.CDN.LONG.DQ.YLD/json{q}"), {"BD.CDN.LONG.DQ.YLD": "nominal"})
rrb = frame(get(f"BD.CDN.RRB.DQ.YLD/json{q}"), {"BD.CDN.RRB.DQ.YLD": "real"})
be = nom.merge(rrb, on="date").dropna()
be["breakeven"] = be.nominal - be.real
be.to_csv(OUT / "expect_breakeven.csv", index=False, float_format="%.3f")

print(expect.tail(6).to_string(index=False))
print(dist.tail(3).to_string(index=False))
print(be.tail(3).to_string(index=False))
