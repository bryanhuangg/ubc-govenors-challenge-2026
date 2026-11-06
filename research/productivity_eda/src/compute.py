"""Build the variable catalogue, descriptive stats and story-chart data for the EDA page.

Output: data/processed/eda.json  (read by build_page.py)
"""
from __future__ import annotations
import json, sys, warnings
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.tsa.stattools import adfuller

warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).parent))
from load import lfs, valet, valet_group, fred, prod, prod_ind, mfp, sc_series  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "data" / "processed"
OUT.mkdir(parents=True, exist_ok=True)
PRE = ("2015-01-01", "2019-12-31")          # "pre-pandemic normal" benchmark window
CHART_START = "2000-01-01"

q = lambda s: s.resample("QS").mean()
yy = lambda s, n: s.pct_change(n) * 100
logd = lambda s: np.log(s).diff() * 100

SC = "https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid="
VAL = "https://www.bankofcanada.ca/valet/observations/"


def trend_dev(s, a="2010-01-01", b="2019-12-31"):
    y = np.log(s.dropna()); x = np.arange(len(y)); m = (y.index >= a) & (y.index <= b)
    c = np.polyfit(x[m], y[m], 1)
    return pd.Series((y - np.polyval(c, x)) * 100, index=y.index), pd.Series(np.exp(np.polyval(c, x)), index=y.index), c[0]


# ---------------------------------------------------------------- raw series
E, LF, U_ = lfs("15plus_employment"), lfs("15plus_labour_force"), None
UNEMP = LF - E
vac = sc_series("statcan_14100406.csv", **{"North__American__Industry__Classification__System__(NAICS)": "Total, all industries", "Statistics": "Job vacancies"})
npr = sc_series("statcan_17100121.csv", GEO="Canada", **{"Non-permanent__resident__types": "Total, non-permanent residents"})
pop = sc_series("statcan_17100009.csv", GEO="Canada")
lp = prod("Labour productivity")
lp_dev, lp_trend, lp_slope = trend_dev(lp)
us_lp = fred("OPHNFB")
avgh = prod("Average hours worked")
bos_cap = valet_group("BOS", "CAPACITYSOME") + valet_group("BOS", "CAPACITYSIGNIF")
mfp_lp, mfp_ci, mfp_lc, mfp_m = (mfp(v) for v in ["Labour productivity", "Contribution of capital intensity to labour productivity growth",
                                                  "Contribution of labour composition to labour productivity growth", "Multifactor productivity"])

# id: (name, group, series, freq, view_label, tight_when, source, sid, url)
V = {}
def add(id, name, group, s, freq, view, tight, source, sid, url, unit):
    V[id] = dict(name=name, group=group, s=s.dropna(), freq=freq, view=view, tight=tight, source=source, sid=sid, url=url, unit=unit)

G1, G2, G3, G4 = "Labour-market slack", "Output gap and activity", "Productivity and capacity", "Costs, wages and inflation"
add("ur15", "Unemployment rate, 15+", G1, lfs("15plus_unemployment_rate"), "Monthly", "Level", "low", "StatCan LFS 14-10-0287-01", "v2062815", SC+"1410028701", "%")
add("ur2554", "Unemployment rate, core age 25 to 54", G1, lfs("25to54_unemployment_rate"), "Monthly", "Level", "low", "StatCan LFS 14-10-0287-01", "v2062950", SC+"1410028701", "%")
add("er2554", "Employment rate, core age 25 to 54", G1, lfs("25to54_employment_rate"), "Monthly", "Level", "high", "StatCan LFS 14-10-0287-01", "v2062952", SC+"1410028701", "%")
add("pr15", "Participation rate, 15+", G1, lfs("15plus_participation_rate"), "Monthly", "Level", "context", "StatCan LFS 14-10-0287-01", "v2062816", SC+"1410028701", "%")
add("pop15", "Working-age population growth (LFS, 15+)", G1, yy(lfs("15plus_population"), 12), "Monthly", "y/y % change", "context", "StatCan LFS 14-10-0287-01", "v2062809", SC+"1410028701", "% y/y")
add("vacrate", "Job vacancy rate", G1, sc_series("statcan_14100406.csv", **{"North__American__Industry__Classification__System__(NAICS)": "Total, all industries", "Statistics": "Job vacancy rate"}), "Monthly", "Level", "high", "StatCan SEPH 14-10-0406-01", "Total, all industries", SC+"1410040601", "%")
add("vu", "Job vacancies per unemployed person (V/U)", G1, (vac / (UNEMP * 1000)), "Monthly", "Ratio", "high", "Derived: 14-10-0406-01 vacancies / LFS unemployed", "v2062810 minus v2062811", SC+"1410040601", "ratio")
add("lmi", "Labour market indicator (Bank of Canada)", G1, valet("INDINF_LMI_Q"), "Quarterly", "Level, unemployment-rate units", "low", "Bank of Canada Valet", "INDINF_LMI_Q", VAL+"INDINF_LMI_Q", "%")
add("bos_ls", "Firms reporting labour shortages (BOS)", G1, valet("INDINF_SLSALLSEC_Q"), "Quarterly", "% of firms", "high", "Bank of Canada Business Outlook Survey", "INDINF_SLSALLSEC_Q", VAL+"INDINF_SLSALLSEC_Q", "% firms")
add("bos_cap", "Firms with difficulty meeting unexpected demand (BOS)", G1, bos_cap, "Quarterly", "% of firms", "high", "Bank of Canada Business Outlook Survey", "CAPACITYSOME + CAPACITYSIGNIF", "https://www.bankofcanada.ca/valet/observations/group/BOS/json", "% firms")
add("cu", "Industrial capacity utilization", G3, sc_series("statcan_16100109.csv", **{"North__American__Industry__Classification__System__(NAICS)": "Total industrial"}), "Quarterly", "Level", "high", "StatCan 16-10-0109-01", "Total industrial", SC+"1610010901", "%")

add("gap_mpr", "Output gap, current MPR estimate", G2, valet("INDINF_OUTGAPMPR_Q"), "Quarterly", "Level", "high", "Bank of Canada Valet", "INDINF_OUTGAPMPR_Q", VAL+"INDINF_OUTGAPMPR_Q", "% of potential")
add("gap_if", "Output gap, integrated framework", G2, valet("INDINF_OUTGAPI_Q"), "Quarterly", "Level", "high", "Bank of Canada Valet", "INDINF_OUTGAPI_Q", VAL+"INDINF_OUTGAPI_Q", "% of potential")
add("gap_emvf", "Output gap, extended multivariate filter", G2, valet("INDINF_OUTGAPM_Q"), "Quarterly", "Level", "high", "Bank of Canada Valet", "INDINF_OUTGAPM_Q", VAL+"INDINF_OUTGAPM_Q", "% of potential")
add("rgdp", "Real GDP (expenditure-based)", G2, yy(pd.read_csv(Path(__file__).resolve().parents[1]/"data/raw/statcan_36100104__real_gdp.csv").pipe(lambda d: d.set_index(pd.to_datetime(d.ref_period))["value"].astype(float)), 4), "Quarterly", "y/y % change", "context", "StatCan 36-10-0104-01", "v62305752", SC+"3610010401", "% y/y")
add("bgdp", "Business-sector real GDP", G2, yy(prod("Real gross domestic product (GDP)"), 4), "Quarterly", "y/y % change", "context", "StatCan 36-10-0206-01", "Real GDP, business sector", SC+"3610020601", "% y/y")
add("hours", "Business-sector hours worked", G2, yy(prod("Hours worked"), 4), "Quarterly", "y/y % change", "context", "StatCan 36-10-0206-01", "Hours worked, business sector", SC+"3610020601", "% y/y")

add("lp", "Labour productivity, business sector", G3, yy(lp, 4), "Quarterly", "y/y % change", "prod", "StatCan 36-10-0206-01", "Labour productivity, business sector", SC+"3610020601", "% y/y")
add("lp_dev", "Labour productivity vs 2010-19 trend", G3, lp_dev, "Quarterly", "% deviation from trend", "prod", "Derived from 36-10-0206-01", "log-linear trend fit 2010Q1-2019Q4", SC+"3610020601", "% dev.")
add("lp_goods", "Labour productivity, goods sector", G3, yy(prod_ind("Labour productivity", "Business sector, goods"), 4), "Quarterly", "y/y % change", "prod", "StatCan 36-10-0207-01", "Business sector, goods", SC+"3610020701", "% y/y")
add("lp_serv", "Labour productivity, services sector", G3, yy(prod_ind("Labour productivity", "Business sector, services"), 4), "Quarterly", "y/y % change", "prod", "StatCan 36-10-0207-01", "Business sector, services", SC+"3610020701", "% y/y")
add("avgh", "Average hours per job, business sector", G3, (avgh / avgh[PRE[0]:PRE[1]].mean() - 1) * 100, "Quarterly", "% vs 2015-19 average", "high", "StatCan 36-10-0206-01", "Average hours worked", SC+"3610020601", "% dev.")
add("mfp", "Multifactor productivity growth", G3, logd(mfp_m), "Annual", "% change (log)", "prod", "StatCan 36-10-0208-01", "Multifactor productivity, business sector", SC+"3610020801", "%")
add("capint", "Capital intensity contribution to LP growth", G3, logd(mfp_ci), "Annual", "percentage points", "prod", "StatCan 36-10-0208-01", "Contribution of capital intensity", SC+"3610020801", "pp")
add("labcomp", "Labour composition contribution to LP growth", G3, logd(mfp_lc), "Annual", "percentage points", "prod", "StatCan 36-10-0208-01", "Contribution of labour composition", SC+"3610020801", "pp")
add("npr", "Non-permanent residents, share of population", G3, (npr / pop * 100), "Quarterly", "% of population", "context", "StatCan 17-10-0121-01 / 17-10-0009-01", "Total NPRs / total population", SC+"1710012101", "%")
add("us_lp", "US labour productivity, nonfarm business", G3, yy(us_lp, 4), "Quarterly", "y/y % change", "prod", "US BLS via FRED", "OPHNFB", "https://fred.stlouisfed.org/series/OPHNFB", "% y/y")

add("ulc", "Unit labour cost, business sector", G4, yy(prod("Unit labour cost"), 4), "Quarterly", "y/y % change", "high", "StatCan 36-10-0206-01", "Unit labour cost", SC+"3610020601", "% y/y")
add("comp", "Compensation per hour worked, business sector", G4, yy(prod("Total compensation per hour worked"), 4), "Quarterly", "y/y % change", "high", "StatCan 36-10-0206-01", "Total compensation per hour worked", SC+"3610020601", "% y/y")
add("lshare", "Labour share, business sector", G4, prod("Labour share"), "Quarterly", "Index, 2017=100", "high", "StatCan 36-10-0206-01", "Labour share", SC+"3610020601", "index")
add("defl", "Business-sector output price (implicit deflator)", G4, yy(prod("Implicit price deflator"), 4), "Quarterly", "y/y % change", "context", "StatCan 36-10-0206-01", "Implicit price deflator", SC+"3610020601", "% y/y")
add("ulc_te", "Unit labour cost, total economy", G4, valet("INDINF_ULCTE_Q"), "Quarterly", "y/y % change", "high", "Bank of Canada Valet", "INDINF_ULCTE_Q", VAL+"INDINF_ULCTE_Q", "% y/y")
add("w_lfsm", "Wage growth, LFS-Micro (composition-adjusted)", G4, valet("INDINF_LFSMICRO_Q"), "Quarterly", "y/y % change", "high", "Bank of Canada Valet", "INDINF_LFSMICRO_Q", VAL+"INDINF_LFSMICRO_Q", "% y/y")
add("w_seph", "Wage growth, SEPH", G4, valet("INDINF_SEPHWC_Q"), "Quarterly", "y/y % change", "high", "Bank of Canada Valet", "INDINF_SEPHWC_Q", VAL+"INDINF_SEPHWC_Q", "% y/y")
add("w_nac", "Wage growth, National Accounts", G4, valet("INDINF_NACWC_Q"), "Quarterly", "y/y % change", "high", "Bank of Canada Valet", "INDINF_NACWC_Q", VAL+"INDINF_NACWC_Q", "% y/y")
add("w_lfs", "Wage growth, LFS", G4, valet("INDINF_LFSWC_Q"), "Quarterly", "y/y % change", "high", "Bank of Canada Valet", "INDINF_LFSWC_Q", VAL+"INDINF_LFSWC_Q", "% y/y")
add("cpi_trim", "CPI-trim", G4, valet("CPI_TRIM"), "Monthly", "y/y % change", "high", "Bank of Canada Valet", "CPI_TRIM", VAL+"CPI_TRIM", "% y/y")
add("cpi_median", "CPI-median", G4, valet("CPI_MEDIAN"), "Monthly", "y/y % change", "high", "Bank of Canada Valet", "CPI_MEDIAN", VAL+"CPI_MEDIAN", "% y/y")
add("us_ulc", "US unit labour cost, nonfarm business", G4, yy(fred("ULCNFB"), 4), "Quarterly", "y/y % change", "context", "US BLS via FRED", "ULCNFB", "https://fred.stlouisfed.org/series/ULCNFB", "% y/y")

GAP = V["gap_mpr"]["s"]

# ---------------------------------------------------------------- stats
def stats(v):
    s = v["s"]; s = s[np.isfinite(s)]
    pre = s[PRE[0]:PRE[1]]
    last, ld = float(s.iloc[-1]), s.index[-1]
    per = {"Monthly": 12, "Quarterly": 4, "Annual": 1}[v["freq"]]
    out = dict(n=int(len(s)), start=s.index[0].strftime("%Y-%m"), end=ld.strftime("%Y-%m"), latest=last,
               mean=float(s.mean()), median=float(s.median()), sd=float(s.std()),
               min=float(s.min()), min_date=s.idxmin().strftime("%Y-%m"), max=float(s.max()), max_date=s.idxmax().strftime("%Y-%m"),
               pctile=float((s < last).mean() * 100),
               chg_1y=float(last - s.iloc[-1 - per]) if len(s) > per else None)
    if len(pre) >= 3:
        out.update(pre_mean=float(pre.mean()), pre_sd=float(pre.std()), vs_pre=float(last - pre.mean()),
                   z_pre=float((last - pre.mean()) / pre.std()) if pre.std() > 0 else None)
    try:
        out["adf_p"] = float(adfuller(s.values, autolag="AIC")[1])
    except Exception:
        out["adf_p"] = None
    out["ar1"] = float(s.autocorr(1))
    qs = q(s) if v["freq"] == "Monthly" else s
    if v["freq"] != "Annual":
        d = pd.concat([qs, GAP], axis=1, sort=True).dropna()
        d = d.loc["2003":"2019"]
        out["corr_gap"] = float(d.corr().iloc[0, 1]) if len(d) > 12 else None
    # signal vs pre-pandemic normal
    t = v["tight"]
    if t in ("high", "low") and out.get("pre_sd"):
        z = out["z_pre"] if t == "high" else -out["z_pre"]
        out["signal"] = "tighter" if z > 0.5 else "looser" if z < -0.5 else "normal"
    return out

for k, v in V.items():
    v["stats"] = stats(v)

# ---------------------------------------------------------------- story analytics
story = {}
# 1. Okun wedge
u15q, u25q = q(V["ur15"]["s"]), q(V["ur2554"]["s"])
ok = {}
for tag, uu in [("u15", u15q), ("u25", u25q)]:
    d = pd.concat([GAP, uu], axis=1, keys=["gap", "u"], sort=True).dropna()
    tr = d.loc["2003":"2019"]
    m = sm.OLS(tr.gap, sm.add_constant(tr.u)).fit()
    pred = m.params.const + m.params.u * d.u
    ok[tag] = dict(beta=float(m.params.u), ustar=float(-m.params.const / m.params.u), r2=float(m.rsquared),
                   n=int(m.nobs), implied=pred, wedge=d.gap - pred, scatter=d)
def _be(o, uu):
    lastu = float(uu.loc[o["implied"].index[-1]]); return lastu, lastu - float(GAP.iloc[-1]) / o["beta"]
story["okun"] = {t: dict(last_u=_be(o, {"u15": u15q, "u25": u25q}[t])[0], breakeven_ustar=_be(o, {"u15": u15q, "u25": u25q}[t])[1],
                         u_min_2003_19=float({"u15": u15q, "u25": u25q}[t].loc["2003":"2019"].min()),
                         sens={str(us): float(o["beta"] * (_be(o, {"u15": u15q, "u25": u25q}[t])[0] - us)) for us in (5.5, 6.0, 6.5, 7.0)},beta=o["beta"], ustar=o["ustar"], r2=o["r2"], n=o["n"],
                         last_date=o["implied"].index[-1].strftime("%Y-%m"), last_implied=float(o["implied"].iloc[-1]),
                         last_gap=float(GAP.iloc[-1]), last_wedge=float(o["wedge"].iloc[-1]),
                         wedge_mean_2003_19=float(o["wedge"].loc["2003":"2019"].mean()))
                 for t, o in ok.items()}

# 2. where the unemployment rise came from
t0 = "2022-07-01"
story["supply"] = dict(t0=t0, u0=float(V["ur15"]["s"][t0]), u1=float(V["ur15"]["s"].iloc[-1]), t1=V["ur15"]["s"].index[-1].strftime("%Y-%m"),
                       lf_g=float((LF.iloc[-1] / LF[t0] - 1) * 100), e_g=float((E.iloc[-1] / E[t0] - 1) * 100),
                       pop_g=float((lfs("15plus_population").iloc[-1] / lfs("15plus_population")[t0] - 1) * 100),
                       peak_u=float(V["ur15"]["s"][t0:].max()), peak_u_date=V["ur15"]["s"][t0:].idxmax().strftime("%Y-%m"))
# 3. productivity vs trend, CA vs US
b = "2019-10-01"
story["prod"] = dict(trend_pct_yr=float(lp_slope * 400), dev_last=float(lp_dev.iloc[-1]), last=lp.index[-1].strftime("%Y-%m"),
                     ca_since19=float((lp.iloc[-1] / lp[b] - 1) * 100), us_since19=float((us_lp.iloc[-1] / us_lp[b] - 1) * 100),
                     us_last=us_lp.index[-1].strftime("%Y-%m"), q_last=float(yy(lp, 1).iloc[-1]), q_prev=float(yy(lp, 1).iloc[-2]))
# 4. growth accounting averages
ga = pd.DataFrame({"lp": logd(mfp_lp), "capint": logd(mfp_ci), "labcomp": logd(mfp_lc), "mfp": logd(mfp_m)}).dropna()
story["growth_acct"] = {per: ga.loc[a:z].mean().round(3).to_dict() for per, (a, z) in
                        {"2001-2007": ("2001", "2007"), "2010-2019": ("2010", "2019"), "2020-2023": ("2020", "2023")}.items()}
# 5. cost decomposition (latest)
story["costs"] = dict(ulc=V["ulc"]["stats"]["latest"], comp=V["comp"]["stats"]["latest"], lp=V["lp"]["stats"]["latest"],
                      defl=V["defl"]["stats"]["latest"], ulc_pre=V["ulc"]["stats"]["pre_mean"], comp_pre=V["comp"]["stats"]["pre_mean"])

# ---------------------------------------------------------------- serialise
def ser(s, start=CHART_START, nd=3):
    s = s.dropna(); s = s[s.index >= start]
    return [[d.strftime("%Y-%m-%d"), round(float(x), nd)] for d, x in s.items()]

charts = {
    "okun_lines": {"gap": ser(GAP), "implied_u15": ser(ok["u15"]["implied"]), "implied_u25": ser(ok["u25"]["implied"])},
    "okun_scatter": [[d.strftime("%Y-%m-%d"), round(r.u, 2), round(r.gap, 2)] for d, r in ok["u15"]["scatter"].iterrows()],
    "supply": {"lf": ser((LF / LF[t0] - 1) * 100, "2019-01-01"), "e": ser((E / E[t0] - 1) * 100, "2019-01-01")},
    "prod_trend": {"lp": ser(lp, "2005-01-01"), "trend": ser(lp_trend, "2005-01-01")},
    "ca_us": {"ca": ser(lp / lp[b] * 100, "2015-01-01"), "us": ser(us_lp / us_lp[b] * 100, "2015-01-01")},
    "growth_acct": [[int(d.year), round(r.capint, 2), round(r.labcomp, 2), round(r.mfp, 2), round(r.lp, 2)] for d, r in ga.loc["2000":].iterrows()],
    "cost": {"ulc": ser(V["ulc"]["s"], "2010-01-01"), "comp": ser(V["comp"]["s"], "2010-01-01"), "lp": ser(V["lp"]["s"], "2010-01-01")},
    "util": {"avgh": ser(V["avgh"]["s"], "2005-01-01"), "cu": ser(V["cu"]["s"] - V["cu"]["stats"]["pre_mean"], "2005-01-01")},
}
out = dict(asof=pd.Timestamp.today().strftime("%Y-%m-%d"), pre_window=PRE, story=story, charts=charts,
           variables={k: {kk: (ser(vv) if kk == "s" else vv) for kk, vv in v.items()} for k, v in V.items()})
(OUT / "eda.json").write_text(json.dumps(out, default=float))
print("wrote", OUT / "eda.json", round((OUT / "eda.json").stat().st_size / 1e3), "KB")
if __name__ == "__main__":
    rows = []
    for k, v in V.items():
        s = v["stats"]
        rows.append([k, v["freq"][0], s["end"], round(s["latest"], 2), round(s.get("pre_mean", np.nan), 2), round(s.get("z_pre") or np.nan, 2),
                     s.get("signal", ""), round(s["pctile"]), round(s["adf_p"] or np.nan, 3), round(s.get("corr_gap") or np.nan, 2), round(s["chg_1y"] or np.nan, 2)])
    print(pd.DataFrame(rows, columns=["id", "f", "end", "latest", "pre", "z", "signal", "pct", "adf_p", "corr_gap", "chg1y"]).to_string())
    print(json.dumps(story, indent=1, default=float))
