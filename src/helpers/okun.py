"""Okun's law as a check on the Bank of Canada's output gap.

Okun's law ties the output gap to the unemployment rate: gap = c + beta * u, so the gap is zero at
u* = -c / beta. Fitted on 2003-2019 and applied to today's unemployment rate, it gives a labour-market
reading of slack to set against the Bank's estimate. This module builds the data and every variant
the slack check uses; the notebook ``notebooks/2026-10-11_okun_slack_check.ipynb`` runs them.

    from helpers import okun
    D = okun.load()                       # quarterly panel, live from Valet and StatCan
    okun.slack_checks(D)                  # the headline table: each check's implied gap and 68% band

Two checks lead, because the simple constant-u* fit fails a break test at 2010 and out of sample:

- **real-time**: Okun fitted on the Bank's *real-time* gap (what it believed at the time, 2011-2019),
  so it is compared like with like against today's real-time estimate. Current-vintage gaps are revised
  toward less slack by about 0.85 pt on average.
- **drifting u***: a time-varying intercept (random walk), so u* can fall over time, with its drift
  variance fixed at the 2003-2019 pace (``DRIFT_SIGMA2``).

Sources (all public, no key): Valet ``INDINF_OUTGAP*_Q`` and ``INDINF_LMI_Q``, the Business Outlook
Survey capacity and labour-shortage balances, ``CPI_TRIM``; StatCan LFS 14-10-0287-01 by age and real
GDP 36-10-0104-01.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

from . import data

LFS_VECTORS = {   # StatCan 14-10-0287-01, Canada, total gender, seasonally adjusted, monthly
    "lf_15p": "v2062810", "lf_1524": "v2062837", "lf_2554": "v2062945", "lf_55p": "v2062972",
    "ur_15p": "v2062815", "ur_1524": "v2062842", "ur_2554": "v2062950", "ur_55p": "v2062977",
    "pop_15p": "v2062809",
}
GDP_VECTOR = "v62305752"      # StatCan 36-10-0104-01, real GDP, chained 2017 dollars, SAAR, quarterly
GAPS = {"gap": "INDINF_OUTGAPMPR_Q",    # the MPR's current estimate, every past quarter revised
        "gap_i": "INDINF_OUTGAPI_Q",    # integrated framework
        "gap_m": "INDINF_OUTGAPM_Q",    # extended multivariate filter
        "gap_rt": "INDINF_OUTGAPR_Q",   # real time: what the Bank estimated at the time, 2011Q3 on
        "lmi": "INDINF_LMI_Q"}          # labour market indicator, in unemployment-rate units
BOS = {"CAPACITYSOME", "CAPACITYSIGNIF", "LABSHORTYES"}
AGES = ("1524", "2554", "55p")
FIT = ("2003", "2019")          # pre-pandemic fitting window
REALTIME_FIT = ("2011", "2019")  # the real-time gap starts in 2011Q3
DRIFT_SIGMA2 = 0.01              # u* drift variance: about 0.13 pt a year, the 2003-19 pace


# --- data --------------------------------------------------------------------------------------

def _quarterly_mean(df: pd.DataFrame) -> pd.DataFrame:
    """Quarterly mean of monthly data, dropping a latest quarter that is not yet complete."""
    q = df.resample("QS").mean()
    if df.index.max().month % 3 != 0:
        q = q.iloc[:-1]
    return q


def load() -> pd.DataFrame:
    """Quarterly panel for every check, on a continuous quarterly index.

    Columns: the five Bank measures in ``GAPS`` and ``gap_avg`` (mean of the MPR, integrated and
    multivariate gaps); LFS labour force and unemployment rates by age and the 15+ population; ``ur_fix``,
    the unemployment rate at fixed 2003-2019 age shares of the labour force (weights in
    ``attrs["age_weights"]``); ``gdp``; BOS ``cap`` (share of firms with some or significant capacity
    pressures) and ``lsh`` (share reporting labour shortages); ``cpi_trim``.
    """
    lfs = data.statcan_vector(*LFS_VECTORS.values(), n=2000)
    lfs = _quarterly_mean(lfs.rename(columns={v: k for k, v in LFS_VECTORS.items()}))
    shares = lfs[[f"lf_{a}" for a in AGES]].div(lfs["lf_15p"], axis=0)
    w = shares.loc[FIT[0]:FIT[1]].mean()
    w.index = list(AGES)
    lfs["ur_fix"] = sum(w[a] * lfs[f"ur_{a}"] for a in AGES)

    gdp = data.statcan_vector(GDP_VECTOR, n=2000).iloc[:, 0].rename("gdp")
    valet = data.valet(*GAPS.values(), *sorted(BOS))
    gaps = valet[list(GAPS.values())].rename(columns={v: k for k, v in GAPS.items()})
    gaps["gap_avg"] = gaps[["gap", "gap_i", "gap_m"]].mean(axis=1)
    bos = pd.DataFrame({"cap": valet["CAPACITYSOME"] + valet["CAPACITYSIGNIF"], "lsh": valet["LABSHORTYES"]})
    trim = _quarterly_mean(data.valet("CPI_TRIM"))["CPI_TRIM"].rename("cpi_trim")

    D = pd.concat([gaps, lfs, gdp, bos, trim], axis=1).sort_index()
    D = D.reindex(pd.date_range(D.index.min(), D.index.max(), freq="QS"))
    D.attrs["age_weights"] = w.to_dict()
    return D


def latest(D: pd.DataFrame, column: str = "gap") -> pd.Timestamp:
    """Latest quarter with ``column`` observed (the Bank's gap: 2026Q1 as of the July 2026 MPR)."""
    return D[column].last_valid_index()


# --- the level form: gap = c + beta * x ----------------------------------------------------------

def level_fit(D: pd.DataFrame, y: str = "gap", x: str = "ur_15p", window: tuple[str, str] = FIT):
    """OLS of ``y`` on ``x`` over ``window``: returns (plain fit, fit with HAC(4) standard errors)."""
    d = D[[y, x]].loc[window[0]:window[1]].dropna()
    X = sm.add_constant(d[x])
    return sm.OLS(d[y], X).fit(), sm.OLS(d[y], X).fit(cov_type="HAC", cov_kwds={"maxlags": 4})


def x_star(fit, x: str = "ur_15p") -> float:
    """The value of ``x`` at which the fitted gap is zero (u* for an unemployment rate)."""
    return -fit.params["const"] / fit.params[x]


def implied(fit, value: float, x: str = "ur_15p") -> float:
    return fit.params["const"] + fit.params[x] * value


def predict(hac_fit, value: float, alpha: float = 0.32) -> dict:
    """Implied gap at ``value``, with the band for the mean and for one quarter's observation
    (the prediction interval, the right one for a single quarter's gap)."""
    f = hac_fit.get_prediction(np.array([[1.0, value]])).summary_frame(alpha=alpha).iloc[0]
    return {"implied": f["mean"], "mean_lo": f["mean_ci_lower"], "mean_hi": f["mean_ci_upper"],
            "obs_lo": f["obs_ci_lower"], "obs_hi": f["obs_ci_upper"]}


def bootstrap_ustar(D: pd.DataFrame, block: int = 8, reps: int = 4000, seed: int = 1) -> np.ndarray:
    """Moving-block bootstrap of u* in the baseline fit (blocks of ``block`` quarters keep the residuals'
    strong autocorrelation)."""
    d = D[["gap", "ur_15p"]].loc[FIT[0]:FIT[1]].dropna()
    y, x, n = d["gap"].to_numpy(), d["ur_15p"].to_numpy(), len(d)
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(reps):
        idx = np.concatenate([np.arange(s, s + block) for s in rng.integers(0, n - block, size=n // block + 1)])[:n]
        b = np.polyfit(x[idx], y[idx], 1)
        out.append(-b[1] / b[0])
    return np.array(out)


def reverse_and_geometric(D: pd.DataFrame, at: pd.Timestamp) -> dict:
    """Two answers to OLS attenuation: u regressed on the gap, and the geometric-mean slope."""
    d = D[["gap", "ur_15p"]].loc[FIT[0]:FIT[1]].dropna()
    r = sm.OLS(d["ur_15p"], sm.add_constant(d["gap"])).fit()
    u = D.at[at, "ur_15p"]
    gm = -np.sqrt(d["gap"].var() / d["ur_15p"].var())
    c = d["gap"].mean() - gm * d["ur_15p"].mean()
    return {"reverse: u*": r.params["const"], "reverse: implied gap": (u - r.params["const"]) / r.params["gap"],
            "geometric: slope": gm, "geometric: u*": -c / gm, "geometric: implied gap": c + gm * u}


def windows(D: pd.DataFrame, at: pd.Timestamp, spans) -> pd.DataFrame:
    """The baseline fit on each (start, end) window: slope, u*, R2 and the implied gap at ``at``."""
    rows = {}
    for a, b in spans:
        m, _ = level_fit(D, window=(a, b))
        rows[f"{a}-{b}"] = {"n": int(m.nobs), "beta": m.params["ur_15p"], "u*": x_star(m), "R2": m.rsquared,
                            "implied gap": implied(m, D.at[at, "ur_15p"])}
    return pd.DataFrame(rows).T


def chow(D: pd.DataFrame, split: str = "2010") -> tuple[float, float]:
    """Chow test for a break in the baseline fit at ``split``: (F, p)."""
    m, _ = level_fit(D)
    m1, _ = level_fit(D, window=(FIT[0], str(int(split) - 1)))
    m2, _ = level_fit(D, window=(split, FIT[1]))
    k, rss_u = 2, m1.ssr + m2.ssr
    F = ((m.ssr - rss_u) / k) / (rss_u / (m.nobs - 2 * k))
    return F, 1 - stats.f.cdf(F, k, m.nobs - 2 * k)


def out_of_sample(D: pd.DataFrame, train=("2003", "2012"), test=("2013", "2019")) -> dict:
    """Fit on ``train``, predict the gap on ``test``; against the naive forecast of the training mean."""
    m, _ = level_fit(D, window=train)
    t = D[["gap", "ur_15p"]].loc[test[0]:test[1]].dropna()
    err = t["gap"] - implied(m, t["ur_15p"])
    naive = t["gap"] - D["gap"].loc[train[0]:train[1]].mean()
    return {"RMSE": np.sqrt((err ** 2).mean()), "mean error": err.mean(), "naive RMSE": np.sqrt((naive ** 2).mean())}


def trend_ustar(D: pd.DataFrame, at: pd.Timestamp) -> dict:
    """u* on a linear time trend over the fitting window, extrapolated to ``at``."""
    d = D[["gap", "ur_15p"]].loc[FIT[0]:FIT[1]].dropna().copy()
    d["t"] = np.arange(len(d)) / 4
    m = sm.OLS(d["gap"], sm.add_constant(d[["ur_15p", "t"]])).fit()
    t_at = (at - d.index[0]).days / 365.25
    b = m.params["ur_15p"]
    return {"beta": b, "u* change per year": -m.params["t"] / b, "u* at start": -m.params["const"] / b,
            "u* at end of fit": -(m.params["const"] + m.params["t"] * d["t"].iloc[-1]) / b,
            "u* extrapolated": -(m.params["const"] + m.params["t"] * t_at) / b,
            "implied gap": m.params["const"] + b * D.at[at, "ur_15p"] + m.params["t"] * t_at, "R2": m.rsquared}


def wedge(D: pd.DataFrame) -> pd.Series:
    """Bank gap minus the baseline Okun-implied gap, every quarter."""
    m, _ = level_fit(D)
    d = D[["gap", "ur_15p"]].dropna()
    return (d["gap"] - implied(m, d["ur_15p"])).rename("wedge")


# --- real-time gaps and revisions ----------------------------------------------------------------

def revisions(D: pd.DataFrame) -> pd.Series:
    """Current-vintage minus real-time gap: how far the Bank later revised each quarter's estimate."""
    r = D[["gap", "gap_rt"]].dropna()
    return (r["gap"] - r["gap_rt"]).rename("revision")


def realtime_check(D: pd.DataFrame, at: pd.Timestamp, bank: float) -> dict:
    """Okun on the real-time gap (2011-2019), at ``at``: implied gap, 68% prediction interval, and the
    probability the gap is smaller (less negative) than ``bank``."""
    _, h = level_fit(D, y="gap_rt", window=REALTIME_FIT)
    p = predict(h, D.at[at, "ur_15p"])
    sd = p["obs_hi"] - p["implied"]
    return {"implied": p["implied"], "lo": p["obs_lo"], "hi": p["obs_hi"],
            "P(gap above Bank)": 1 - stats.norm.cdf((bank - p["implied"]) / sd),
            "beta": h.params["ur_15p"], "u*": x_star(h), "n": int(h.nobs)}


# --- time-varying u* (unobserved components) -----------------------------------------------------

def _uc(d: pd.DataFrame):
    return sm.tsa.UnobservedComponents(d["gap"], level="llevel", exog=d[["ur_15p"]])


def drifting_ustar(D: pd.DataFrame, at: pd.Timestamp, bank: float, sigma2_level: float | None = DRIFT_SIGMA2) -> dict:
    """Okun with a random-walk intercept fitted on 2003-2019, so u* can drift. ``sigma2_level`` fixes the
    drift variance (None = estimate it, which piles it up at its largest plausible value). The band adds
    the drift accumulated from the end of the fit to ``at`` and one quarter's noise."""
    d = D[["gap", "ur_15p"]].loc[FIT[0]:FIT[1]].dropna()
    r = _uc(d).fit(disp=False) if sigma2_level is None else _uc(d).fit_constrained({"sigma2.level": sigma2_level}, disp=False)
    s2l, s2i, b = r.params["sigma2.level"], r.params["sigma2.irregular"], r.params["beta.ur_15p"]
    c, v = r.filtered_state[0, -1], r.filtered_state_cov[0, 0, -1]
    steps = len(pd.date_range(d.index[-1], at, freq="QS")) - 1
    sd = np.sqrt(v + steps * s2l + s2i)
    mu = c + b * D.at[at, "ur_15p"]
    return {"sigma2 level": s2l, "u* drift, pt a year": np.sqrt(4 * s2l) / abs(b), "beta": b,
            "u* at end of fit": -c / b, "implied": mu, "lo": mu - sd, "hi": mu + sd,
            "P(gap above Bank)": 1 - stats.norm.cdf((bank - mu) / sd)}


def ustar_path(D: pd.DataFrame, through: pd.Timestamp | None = None) -> pd.Series:
    """Smoothed u* from the free UC fit. With ``through``, fits through that quarter instead, leaving out
    2020-2021, to show the u* today's data would need."""
    if through is None:
        d = D[["gap", "ur_15p"]].loc[FIT[0]:FIT[1]].dropna()
    else:
        d = D[["gap", "ur_15p"]].loc[FIT[0]:through].copy()
        d.loc["2020":"2021", "gap"] = np.nan
        d = d.dropna(subset=["ur_15p"])
    r = _uc(d).fit(disp=False)
    return pd.Series(-r.smoothed_state[0] / r.params["beta.ur_15p"], index=d.index, name="u*")


# --- the difference form: growth and the change in unemployment ---------------------------------

def difference_form(D: pd.DataFrame, control: str | None = None, quarters=()) -> tuple[pd.Series, pd.DataFrame]:
    """Four-quarter change in unemployment on four-quarter GDP growth (2003-2019, HAC), optionally with
    labour-force (``"lf"``) or population (``"pop"``) growth. Returns the coefficients and, for each of
    ``quarters``, actual growth, the breakeven growth that keeps unemployment flat, and actual and
    predicted unemployment changes."""
    g = (100 * np.log(D["gdp"])).diff(4).rename("g")
    du = D["ur_15p"].diff(4).rename("du")
    cols = [g, du]
    if control:
        cols.append((100 * np.log(D[{"lf": "lf_15p", "pop": "pop_15p"}[control]])).diff(4).rename("c"))
    dd = pd.concat(cols, axis=1)
    tr = dd.loc[FIT[0]:FIT[1]].dropna()
    X = ["g"] + (["c"] if control else [])
    m = sm.OLS(tr["du"], sm.add_constant(tr[X])).fit(cov_type="HAC", cov_kwds={"maxlags": 4})
    rows = {}
    for q in map(pd.Timestamp, quarters):
        c = dd.at[q, "c"] if control else 0.0
        be = -(m.params["const"] + (m.params["c"] * c if control else 0)) / m.params["g"]
        rows[q.to_period("Q")] = {"GDP growth": dd.at[q, "g"], "breakeven growth": be, "change in u": dd.at[q, "du"],
                                  "predicted change in u": m.params["const"] + m.params["g"] * dd.at[q, "g"]
                                  + (m.params["c"] * c if control else 0)}
        if control:
            rows[q.to_period("Q")][f"{control} growth"] = c
    out = m.params.rename({"g": "GDP growth", "c": f"{control} growth"})
    out["R2"] = m.rsquared
    return out, pd.DataFrame(rows).T


# --- survey and inflation cross-checks -----------------------------------------------------------

def survey_implied(D: pd.DataFrame, x: str, at: pd.Timestamp) -> dict:
    """Gap implied by a BOS balance (``"cap"`` or ``"lsh"``), fitted on 2003-2019."""
    m, _ = level_fit(D, x=x)
    return {"value": D.at[at, x], "implied": implied(m, D.at[at, x], x), "R2": m.rsquared}


def _phillips_frame(D: pd.DataFrame) -> pd.DataFrame:
    m, _ = level_fit(D)
    P = D[["cpi_trim", "gap", "gap_rt"]].copy()
    P["okun"] = implied(m, D["ur_15p"])
    P["trim_f4"] = D["cpi_trim"].shift(-4)
    return P


def phillips(D: pd.DataFrame, window: tuple[str, str], slacks=("gap", "okun", "gap_rt")) -> pd.DataFrame:
    """Which slack measure predicts CPI-trim a year ahead: CPI-trim(t+4) on CPI-trim(t) and slack(t), HAC(4).
    ``okun`` is the baseline Okun-implied gap from unemployment."""
    P, rows = _phillips_frame(D), {}
    for s in slacks:
        d = P[["trim_f4", "cpi_trim", s]].loc[window[0]:window[1]].dropna()
        if len(d) < 20:
            continue
        m = sm.OLS(d["trim_f4"], sm.add_constant(d[["cpi_trim", s]])).fit(cov_type="HAC", cov_kwds={"maxlags": 4})
        rows[s] = {"n": int(m.nobs), "coef": m.params[s], "t": m.tvalues[s], "R2": m.rsquared}
    return pd.DataFrame(rows).T


def phillips_oos(D: pd.DataFrame, test=("2023", "2025-04"), slacks=("gap", "okun")) -> pd.DataFrame:
    """Fit the Phillips test on 2003-2019 and forecast CPI-trim a year ahead over ``test``."""
    P, rows = _phillips_frame(D), {}
    for s in slacks:
        tr = P[["trim_f4", "cpi_trim", s]].loc[FIT[0]:FIT[1]].dropna()
        m = sm.OLS(tr["trim_f4"], sm.add_constant(tr[["cpi_trim", s]])).fit()
        t = P[["trim_f4", "cpi_trim", s]].loc[test[0]:test[1]].dropna()
        e = t["trim_f4"] - m.predict(sm.add_constant(t[["cpi_trim", s]]))
        rows[s] = {"n": len(t), "RMSE": np.sqrt((e ** 2).mean()), "mean error": e.mean()}
    return pd.DataFrame(rows).T


# --- the headline table --------------------------------------------------------------------------

def slack_checks(D: pd.DataFrame) -> pd.DataFrame:
    """Each check's implied output gap with its 68% band where it has one, and the Bank's own estimate.
    Okun checks are at the Bank's latest gap quarter; survey checks at the latest survey."""
    at, at_bos = latest(D, "gap"), latest(D, "lsh")
    bank = D.at[at, "gap"]
    q = lambda t: str(t.to_period("Q"))
    rt, dr = realtime_check(D, at, bank), drifting_ustar(D, at, bank)
    cap, lsh = survey_implied(D, "cap", at_bos), survey_implied(D, "lsh", at_bos)
    rows = [
        ("Okun, real-time gaps", q(at), rt["implied"], rt["lo"], rt["hi"], rt["P(gap above Bank)"]),
        ("Okun, drifting u*", q(at), dr["implied"], dr["lo"], dr["hi"], dr["P(gap above Bank)"]),
        ("Firms reporting labour shortages (BOS)", q(at_bos), lsh["implied"], np.nan, np.nan, np.nan),
        ("Firms short of capacity (BOS)", q(at_bos), cap["implied"], np.nan, np.nan, np.nan),
        ("Bank of Canada, MPR", q(at), bank, np.nan, np.nan, np.nan),
    ]
    return pd.DataFrame(rows, columns=["check", "quarter", "gap", "lo", "hi", "P(gap above Bank)"]).set_index("check")
