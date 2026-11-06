"""The empirical test in Beaudry, Carter and Lahiri (2026), Section 7, eq. (7.36), for the US and Canada.

    E_{t}[inflation over next year] = a + b * inflation_{t-1} + c * tightness_{t-1} + u_t

Theory: b ~ (1 - lam*phibar)^(k-1) is the AVERAGE pass-through of past overheating into expectations, so the residual
u_t = [(1 - lam*phi_t)^(k-1) - (1 - lam*phibar)^(k-1)] * x_{t-1} is positive when the economy is overheating AND the
central bank is looser than its average stance (looking through), and falls back (or turns negative) after a pivot.

Each spec is estimated by OLS with Newey-West (4 lags) standard errors. Residuals are in-sample unless the spec name
says 'pre-2020 fit', in which case the model is fitted on data before 2020 and the residuals after are out of sample.
Run: python residuals.py   (writes out/residuals.json, out/regressions.txt)
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

OUT = Path(__file__).parent / "out"
us = pd.read_csv(OUT / "us_quarterly.csv", index_col=0, parse_dates=True)
ca = pd.read_csv(OUT / "ca_quarterly.csv", index_col=0, parse_dates=True)

for d in (us, ca):
    for c in list(d.columns):
        d[c + "_L1"] = d[c].shift(1)
us["vu_hi_L1"] = us["vu_L1"].where(us["vu_L1"] > 1, 0.0)   # Benigno-Eggertsson style kink: extra slope when V/U > 1
ca["vu_hi_L1"] = ca["vu_L1"].where(ca["vu_L1"] > ca["vu"].loc[:"2019"].quantile(0.9), 0.0)


def run(df, y, xs, start, end, fit_end=None, name=""):
    d = df.loc[start:end, [y] + xs].dropna()
    fit = d.loc[:fit_end] if fit_end else d
    m = sm.OLS(fit[y], sm.add_constant(fit[xs])).fit(cov_type="HAC", cov_kwds={"maxlags": 4})
    pred = m.predict(sm.add_constant(d[xs], has_constant="add"))
    resid = d[y] - pred
    return {"name": name, "y": y, "xs": xs, "start": str(d.index.min().date()), "end": str(d.index.max().date()),
            "fit_end": fit_end, "n": int(m.nobs), "params": m.params.round(4).to_dict(), "se": m.bse.round(4).to_dict(),
            "r2": round(m.rsquared, 3), "resid_sd": round(float(m.resid.std()), 3),
            "dates": [str(i.date()) for i in d.index], "actual": d[y].round(3).tolist(), "fitted": pred.round(3).tolist(),
            "resid": resid.round(3).tolist(), "summary": m.summary().as_text()}


specs = {
    # ---- US: replication of the paper's Figure 11 ----
    "us_vu_2001": run(us, "exp_mich", ["trim_L1", "vu_L1"], "2001", "2026", name="US: Michigan 1y on trimmed PCE(t-1), V/U(t-1), 2001-"),
    "us_vu_nl_2001": run(us, "exp_mich", ["trim_L1", "vu_L1", "vu_hi_L1"], "2001", "2026", name="US: + V/U>1 kink, 2001-"),
    "us_ugap_1982": run(us, "exp_mich", ["trim_L1", "ugap_L1"], "1982", "2026", name="US: Michigan 1y on trimmed PCE(t-1), unemployment gap(t-1), 1982-"),
    "us_ugap_1990": run(us, "exp_mich", ["trim_L1", "ugap_L1"], "1990", "2026", name="US: same, 1990-"),
    "us_vu_pre2020": run(us, "exp_mich", ["trim_L1", "vu_L1"], "2001", "2026", fit_end="2019-12-31", name="US: V/U spec, pre-2020 fit"),
    # ---- Canada: firms (BOS, 2-year-ahead, implied mean), 2001- ----
    "ca_bos_trim": run(ca, "exp_bos_mean", ["trim_L1", "vu_L1"], "2001", "2026", name="Canada firms (BOS): on CPI-trim(t-1), V/U(t-1)"),
    "ca_bos_cpi": run(ca, "exp_bos_mean", ["cpi_L1", "vu_L1"], "2001", "2026", name="Canada firms (BOS): on total CPI(t-1), V/U(t-1)"),
    "ca_bos_both": run(ca, "exp_bos_mean", ["trim_L1", "cpi_L1", "vu_L1"], "2001", "2026", name="Canada firms (BOS): on CPI-trim, total CPI, V/U"),
    "ca_bos_labshort": run(ca, "exp_bos_mean", ["trim_L1", "labshort_L1"], "2001", "2026", name="Canada firms (BOS): on CPI-trim(t-1), BOS labour shortages(t-1)"),
    "ca_bos_pre2020": run(ca, "exp_bos_mean", ["trim_L1", "vu_L1"], "2001", "2026", fit_end="2019-12-31", name="Canada firms (BOS): trim + V/U, pre-2020 fit"),
    "ca_bos_above3": run(ca, "exp_bos_above3", ["trim_L1", "vu_L1"], "2001", "2026", name="Canada firms: share expecting >3%, on CPI-trim(t-1), V/U(t-1)"),
    # ---- Canada: households (CSCE 1-year), 2014Q4- (short) ----
    "ca_csce_trim": run(ca, "exp_csce_1y", ["trim_L1", "vu_L1"], "2014", "2026", name="Canada households (CSCE 1y): on CPI-trim(t-1), V/U(t-1)"),
    "ca_csce_cpi": run(ca, "exp_csce_1y", ["cpi_L1", "vu_L1"], "2014", "2026", name="Canada households (CSCE 1y): on total CPI(t-1), V/U(t-1)"),
    "ca_csce5_cpi": run(ca, "exp_csce_5y", ["cpi_L1", "vu_L1"], "2014", "2026", name="Canada households (CSCE 5y): on total CPI(t-1), V/U(t-1)"),
}

# Time-varying pass-through: rolling 24-quarter slope of BOS expectations on lagged CPI-trim (V/U held in)
roll = []
d = ca[["exp_bos_mean", "trim_L1", "vu_L1", "cpi_L1"]].dropna().loc["2001":]
for i in range(24, len(d) + 1):
    w = d.iloc[i - 24:i]
    m = sm.OLS(w["exp_bos_mean"], sm.add_constant(w[["cpi_L1", "vu_L1"]])).fit()
    roll.append({"date": str(w.index[-1].date()), "b": round(float(m.params["cpi_L1"]), 3),
                 "se": round(float(m.bse["cpi_L1"]), 3)})

# what drives the latest Canadian residuals: decomposition of the latest fitted values
latest = {}
for key in ["ca_bos_trim", "ca_bos_cpi", "ca_csce_trim", "ca_csce_cpi"]:
    s = specs[key]
    latest[key] = list(zip(s["dates"][-6:], s["actual"][-6:], s["fitted"][-6:], s["resid"][-6:]))

json.dump({"specs": {k: {kk: vv for kk, vv in v.items() if kk != "summary"} for k, v in specs.items()},
           "rolling_bos": roll, "latest": latest,
           "us_policy": us[["ffr", "trim", "cpi", "exp_mich", "vu"]].loc["2015":].round(3).reset_index().astype(str).values.tolist(),
           "ca_series": ca[["trim", "cpi", "vu", "exp_bos_mean", "exp_bos_above3", "exp_csce_1y", "exp_csce_5y", "labshort"]]
           .loc["2001":].round(3).reset_index().astype(str).values.tolist()},
          open(OUT / "residuals.json", "w"))

with open(OUT / "regressions.txt", "w") as f:
    for k, v in specs.items():
        f.write(f"\n\n===== {k}: {v['name']} =====\n{v['summary']}\n")

for k, v in specs.items():
    dd = dict(zip(v["dates"], v["resid"]))
    pick = ["2019-10-01", "2021-01-01", "2021-07-01", "2022-01-01", "2022-04-01", "2022-07-01", "2023-01-01", "2024-01-01",
            "2025-07-01", "2026-01-01", "2026-04-01", "2026-07-01"]
    print(f"{k:16s} n={v['n']:3d} R2={v['r2']:.2f} sd={v['resid_sd']:.2f} b={v['params']} se={v['se']}")
    print("   resid:", " ".join(f"{p[2:7]}:{dd[p]:+.2f}" for p in pick if p in dd))
print("rolling BOS pass-through (headline):", roll[-12:])
for k, v in latest.items(): print(k, v)
