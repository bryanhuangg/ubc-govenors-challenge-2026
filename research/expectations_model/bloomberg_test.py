"""Run the eq. 7.36 residual test on the Bloomberg expectations series and compare with the BOS series."""
import pandas as pd, numpy as np, statsmodels.api as sm
import sys
U = sys.argv[1] if len(sys.argv) > 1 else "../../data/raw/bloomberg/2026-10-26/02_inflation_expectations/"  # folder with the Bloomberg CSVs
ca = pd.read_csv("out/ca_quarterly.csv", index_col=0, parse_dates=True)
cq = pd.read_csv(U + "consensus_cpi_12m_ahead_quarterly.csv")
cq.index = pd.PeriodIndex(cq["quarter"], freq="Q").to_timestamp(); ca["cons12"] = cq["expected_cpi_12m_ahead"]
be = pd.read_csv(U + "canada_10y_breakeven_monthly_2015-2026.csv", parse_dates=["date"]).set_index("date")["breakeven_10y_last"]
ca["be10"] = be.resample("QS").mean()
for c in ["trim", "cpi", "vu"]: ca[c + "_L1"] = ca[c].shift(1)
def run(y, xs, start, end="2026", fit_end=None):
    d = ca.loc[start:end, [y] + xs].dropna(); f = d.loc[:fit_end] if fit_end else d
    m = sm.OLS(f[y], sm.add_constant(f[xs])).fit(cov_type="HAC", cov_kwds={"maxlags": 4})
    r = d[y] - m.predict(sm.add_constant(d[xs], has_constant="add"))
    return m, r
out = []
for name, y, xs, st, fe in [
    ("Consensus 12m: trim+VU, 2020-", "cons12", ["trim_L1", "vu_L1"], "2020", None),
    ("Consensus 12m: CPI+VU, 2020-", "cons12", ["cpi_L1", "vu_L1"], "2020", None),
    ("BOS firms: trim+VU, SAME window 2020-", "exp_bos_mean", ["trim_L1", "vu_L1"], "2020", None),
    ("BOS firms: trim+VU, 2001- (baseline)", "exp_bos_mean", ["trim_L1", "vu_L1"], "2001", None),
    ("10y breakeven: CPI+VU, 2015-", "be10", ["cpi_L1", "vu_L1"], "2015", None),
    ("10y breakeven: CPI+VU, fitted 2015-2019", "be10", ["cpi_L1", "vu_L1"], "2015", "2019-12-31"),
]:
    m, r = run(y, xs, st, fit_end=fe)
    sd = m.resid.std()
    pick = {k: r.get(pd.Timestamp(k)) for k in ["2021-04-01", "2021-10-01", "2022-04-01", "2022-07-01", "2022-10-01", "2023-04-01", "2026-01-01", "2026-04-01", "2026-07-01"]}
    print(f"\n{name}: n={int(m.nobs)} R2={m.rsquared:.2f} resid sd={sd:.2f}")
    print("   coef", {k: f"{v:.2f} ({m.bse[k]:.2f})" for k, v in m.params.items()})
    print("   resid", " ".join(f"{k[:7]}:{v:+.2f}" for k, v in pick.items() if v is not None and not np.isnan(v)), f"| 2026Q3 z={r.iloc[-1]/sd:+.1f}")
# correlation of consensus with realized inflation (mechanical overlap check)
d = ca.loc["2020":, ["cons12", "cpi", "cpi_L1", "exp_bos_mean"]].dropna()
print("\ncorr cons12 with contemporaneous CPI", round(d.cons12.corr(d.cpi), 2), "with lagged CPI", round(d.cons12.corr(d.cpi_L1), 2), "| BOS with lagged CPI", round(d.exp_bos_mean.corr(d.cpi_L1), 2), "| cons12 vs BOS", round(d.cons12.corr(d.exp_bos_mean), 2))
print(ca.loc["2021":, ["cons12", "exp_bos_mean", "be10", "cpi", "trim"]].round(2).to_string())
