# EDA — BCPI_ENERGY

*Generated 2026-10-03T10:22:11 · Bank of Canada Valet · M.ENER*

> Monthly Bank of Canada commodity price index - Energy

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Target for the overnight rate, Total CPI inflation, y/y %, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 3 clear passes (Total CPI inflation, y/y %; CPI-trim, y/y %; Target for the overnight rate), 2 marginal passes (Monthly real GDP by industry, y/y %; Unemployment rate (SA)).

*Why:* Passes for 5 of 5 target(s). Strongest evidence is for CPI-trim, y/y %: it leads it by 11 months with |ρ| = 0.38, above the 0.3 floor; it beats the AR benchmark out of sample at h=[1, 3, 6, 12] (best RMSE ratio 0.921, a 7.9% gain); it Granger-causes it (p = 0.0000 at lag 1). Also a clear pass for Total CPI inflation, y/y %; Target for the overnight rate. Marginal for Monthly real GDP by industry, y/y %: the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate. Marginal for Unemployment rate (SA): the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate.

|  |  |
|---|---|
| Enter the model as | `yoy` — % change, year over year |
| Why | I(1) in levels; y/y is stationary and is the presentation convention |
| Series read as | index or price level (forced by --units index) |
| Order of integration | I(1) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | monthly |
| History | 36.7 years (1990-01-01 → 2026-09-01, n=441) |

**Strengths**

- leads Total CPI inflation, y/y % by 1 periods (|ρ|=0.52)
- beats the AR benchmark for Total CPI inflation, y/y % at h=[1, 3, 6, 12]
- leads CPI-trim, y/y % by 11 periods (|ρ|=0.38)
- beats the AR benchmark for CPI-trim, y/y % at h=[1, 3, 6, 12]
- beats the AR benchmark for Monthly real GDP by industry, y/y % at h=[1, 3]
- beats the AR benchmark for Unemployment rate (SA) at h=[1, 3, 6, 12]
- beats the AR benchmark for Target for the overnight rate at h=[1, 3, 6, 12]

### How this verdict was reached

A variable passes for a target when ANY of the three tests below holds. Passing at least one target gives KEEP, passing none gives WEAK, and a correlation above 0.9 with something already on the shortlist downgrades KEEP to KEEP ONE.

| Test | Passes when | Threshold set in |
|---|---|---|
| Leads the target | peak \|correlation\| >= 0.3 at a positive lead | config.LEAD_CORR |
| Beats the AR benchmark | out-of-sample RMSE ratio < 1.0 at one or more horizons | relationships.oos_gain (fixed at 1.0) |
| Granger causality | lowest p-value across the tested lags < 0.05 | relationships.granger (fixed at 0.05) |

| Target | Leads | Beats AR benchmark | Granger | Result |
|---|---|---|---|---|
| Total CPI inflation, y/y % | yes — ρ=0.52 at lead 1 | yes — best ratio 0.964 (h=[1, 3, 6, 12]) | yes — p=0.0000 at lag 1 | **PASS** |
| CPI-trim, y/y % | yes — ρ=0.38 at lead 11 | yes — best ratio 0.921 (h=[1, 3, 6, 12]) | yes — p=0.0000 at lag 1 | **PASS** |
| Monthly real GDP by industry, y/y % | no — ρ=0.61 at lead 0 | yes — best ratio 0.993 (h=[1, 3]) | yes — p=0.0007 at lag 1 | PASS (marginal) |
| Unemployment rate (SA) | no — ρ=-0.26 at lead 10 | yes — best ratio 0.993 (h=[1, 3, 6, 12]) | yes — p=0.0050 at lag 1 | PASS (marginal) |
| Target for the overnight rate | no — ρ=-0.30 at lead -7 | yes — best ratio 0.911 (h=[1, 3, 6, 12]) | yes — p=0.0014 at lag 1 | **PASS** |

Passed 5 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** The energy component of the Bank of Canada commodity price index: crude oil, natural gas and coal, weighted by Canadian production, in US dollars. Monthly from 1972.

**Channel.** Canada's own energy terms of trade. Mostly crude, so it carries the same shock as Brent, but weighted to the grades Canada sells (WCS discount included).

**Typical lead.** Headline within the month; core and activity over 2 to 6 quarters.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 1 month later (HAC t = 4.10, p = 0.000), which is the sign theory expects: gasoline and fuel move with crude within weeks.
- The correlation peaks with the variable 1 month ahead (ρ = 0.52), so it moves early enough to help a forecast.
- The 5-year rolling correlation moves between 0.171 and 0.911 (latest 0.548) without changing sign: the direction is stable, the strength is not.

**CPI-trim, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 1 month later (HAC t = 4.92, p = 0.000), which is the sign theory expects: energy costs pass into transport and goods prices over the following year.
- The correlation peaks with the variable 11 months ahead (ρ = 0.38), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.462 and 0.855 (latest 0.301) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 3 months later (HAC t = 2.04, p = 0.041), which is the sign theory expects: Canada is a net energy exporter, so higher prices raise income and investment.
- The correlation peaks in the same period (ρ = 0.61): the variable moves with the target, which helps nowcast it more than forecast it.
- The 5-year rolling correlation swings between -0.062 and 0.918 (latest 0.78) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected -, observed -: matches)

- A rise in the variable is followed by a lower target 3 months later (HAC t = -2.41, p = 0.016), which is the sign theory expects: energy investment lowers unemployment in the producing provinces.
- The correlation peaks with the variable 10 months ahead (ρ = -0.26), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.712 and 0.675 (latest -0.06) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 12 months later (HAC t = 2.09, p = 0.036), which is the sign theory expects: an energy-driven rise in inflation and income brings tightening.
- The correlation peaks with the target 7 months ahead (ρ = -0.30): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.818 and 0.772 (latest -0.763) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (% change, year over year), a shock fades by half in 5.1 months. Shocks are moderately persistent and play out within about a year.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 441 |
| Span | 1990-01-01 → 2026-09-01 |
| Frequency | monthly (median gap 31.0 days) |
| Missing periods | 0 |
| Gaps | 0 |
| Duplicate dates | 0 |
| Longest flat run | 0 |
| Last observation | 2026-09-01 (1.0 periods ago) |
| Publication lag | — |

## 2. Transform choice

Transforms defined for this series: `level`, `log`, `diff`, `log_diff`, `pct`, `saar`, `yoy`, `diff2`.

Analysis below uses **`yoy`** (% change, year over year).

## 3. Stationarity and order of integration

**I(1)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.0856 | no | 0.0100 | non-stationary (both tests agree) |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.000 |
| Trend strength | 0.867 |
| Seasonal dummy F-test p | 0.3656 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.872 |
| Shock half-life | 5.1 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0000 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 441 | 1,011.574 | 503.056 | 285.890 | 956.220 | 2,755.750 | 0.46 |
| pre-2020 | 360 | 939.187 | 501.818 | 322.250 | 856.150 | 2,755.750 | 0.73 |
| 2020-2021 | 24 | 1,004.093 | 353.437 | 285.890 | 941.310 | 1,629.980 | -0.03 |
| post-2022 | 57 | 1,471.910 | 270.749 | 1,144.470 | 1,404.380 | 2,274.860 | 1.36 |

### `yoy`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 429 | 8.648 | 37.296 | -75.468 | 2.677 | 308.164 | 1.73 |
| pre-2020 | 348 | 7.266 | 32.039 | -58.709 | 3.157 | 126.036 | 0.51 |
| 2020-2021 | 24 | 36.026 | 85.270 | -75.468 | 0.986 | 308.164 | 1.34 |
| post-2022 | 57 | 5.560 | 30.685 | -42.407 | -3.098 | 86.162 | 0.99 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

5 observations (1.17%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 2021-04-01 | 308.164 | 11.41 |
| 2021-03-01 | 136.733 | 5.01 |
| 2003-02-01 | 126.036 | 4.61 |
| 2021-05-01 | 118.869 | 4.34 |
| 2021-10-01 | 114.805 | 4.19 |

CUSUM test on recursive residuals: p = 0.9771 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 1.55 | 0.2143 | no |
| COVID-19 shock | 3.01 | 0.0503 | no |
| 2022 tightening cycle | 0.18 | 0.8358 | no |

**no break detected at the tested dates**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | 1 | 0.519 | 0.476 | 0.0000 | 0.9642 @ h=6 |
| CPI-trim, y/y % | 11 | 0.376 | 0.117 | 0.0000 | 0.921 @ h=6 |
| Monthly real GDP by industry, y/y % | 0 | 0.610 | 0.610 | 0.0007 | 0.9929 @ h=3 |
| Unemployment rate (SA) | 10 | -0.257 | -0.198 | 0.0050 | 0.9925 @ h=6 |
| Target for the overnight rate | -7 | -0.302 | -0.186 | 0.0014 | 0.9109 @ h=12 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.52 (leads by 1 periods); Granger-causes at lag 1 (p=0.0); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at monthly frequency · 380 overlapping observations (1995-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.887 | 0.893 | 0.007 | 4.10 | 0.978 |
| 3 | 0.654 | 0.674 | 0.021 | 3.82 | 0.977 |
| 6 | 0.379 | 0.428 | 0.049 | 3.43 | 0.964 |
| 12 | 0.047 | 0.092 | 0.045 | 1.20 | 0.983 |

Rolling 5-year correlation ranges 0.171 to 0.911 (latest 0.548) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.38 (leads by 11 periods); Granger-causes at lag 1 (p=0.0); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: Valet CPI_TRIM · aligned at monthly frequency · 380 overlapping observations (1995-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.971 | 0.973 | 0.002 | 4.92 | 0.968 |
| 3 | 0.897 | 0.911 | 0.014 | 4.20 | 0.928 |
| 6 | 0.724 | 0.766 | 0.042 | 3.23 | 0.921 |
| 12 | 0.384 | 0.474 | 0.090 | 2.24 | 0.932 |

Rolling 5-year correlation ranges -0.462 to 0.855 (latest 0.301) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.61 (moves contemporaneously with periods); Granger-causes at lag 1 (p=0.0007); beats the AR benchmark out-of-sample at h=[1, 3]; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at monthly frequency · 343 overlapping observations (1998-01-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.774 | 0.782 | 0.008 | 1.93 | 0.994 |
| 3 | 0.321 | 0.340 | 0.019 | 2.04 | 0.993 |
| 6 | 0.126 | 0.131 | 0.006 | 1.03 | 1.006 |
| 12 | 0.027 | 0.035 | 0.008 | 0.52 | 1.021 |

Rolling 5-year correlation ranges -0.062 to 0.918 (latest 0.78) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.26 (leads by 10 periods); Granger-causes at lag 1 (p=0.005); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at monthly frequency · 428 overlapping observations (1991-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.951 | 0.952 | 0.001 | -1.73 | 0.997 |
| 3 | 0.796 | 0.800 | 0.004 | -2.41 | 0.993 |
| 6 | 0.666 | 0.672 | 0.007 | -2.04 | 0.993 |
| 12 | 0.473 | 0.485 | 0.012 | -1.37 | 0.993 |

Rolling 5-year correlation ranges -0.712 to 0.675 (latest -0.06) — unstable.


### Target for the overnight rate

peak |ρ| = 0.30 (lags by 7 periods); Granger-causes at lag 1 (p=0.0014); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: Valet V39079 · aligned at monthly frequency · 210 overlapping observations (2009-04-01 → 2026-09-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.990 | 0.990 | 0.001 | 1.94 | 0.984 |
| 3 | 0.931 | 0.935 | 0.004 | 1.58 | 0.978 |
| 6 | 0.785 | 0.806 | 0.021 | 1.48 | 0.964 |
| 12 | 0.433 | 0.540 | 0.107 | 2.09 | 0.911 |

Rolling 5-year correlation ranges -0.818 to 0.772 (latest -0.763) — unstable.


## 9. Redundancy against the shortlist

Not run — no shortlist supplied. Pass `--shortlist` once the team has variables selected.

## 10. Figures

![01_series](figures/01_series.png)

![02_distribution](figures/02_distribution.png)

![03_acf_pacf](figures/03_acf_pacf.png)

![04_rolling_moments](figures/04_rolling_moments.png)

![05_stl](figures/05_stl.png)

![06_cross_correlation](figures/06_cross_correlation.png)

![07_rolling_correlation](figures/07_rolling_correlation.png)
