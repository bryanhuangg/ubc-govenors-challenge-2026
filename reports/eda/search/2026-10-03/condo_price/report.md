# EDA — CONDO_PRICE

*Generated 2026-10-03T10:19:47 · Statistics Canada · v1353834718 (table 18100273)*

> Nine census metropolitan area composite

## Verdict

**KEEP — informative for: Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 1 clear pass (Unemployment rate (SA)), 4 fails (Total CPI inflation, y/y %; CPI-trim, y/y %; Monthly real GDP by industry, y/y %; Target for the overnight rate).

*Why:* Passes for 1 of 5 target(s). Strongest evidence is for Unemployment rate (SA): it leads it by 2 quarters with |ρ| = 0.35, above the 0.3 floor. Fails all three tests for Total CPI inflation, y/y %; CPI-trim, y/y %; Monthly real GDP by industry, y/y %; Target for the overnight rate.

|  |  |
|---|---|
| Enter the model as | `diff2` — second difference |
| Why | level and first difference both look non-stationary |
| Series read as | index or price level (forced by --units index) |
| Order of integration | I(2) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | quarterly |
| History | 9.2 years (2017-01-01 → 2026-04-01, n=38) |

**Strengths**

- leads Unemployment rate (SA) by 2 periods (|ρ|=0.35)

**Red flags**

- only 9.2 years of history — thin for a 3-year projection
- publication lag of 121 days limits nowcasting use

### How this verdict was reached

A variable passes for a target when ANY of the three tests below holds. Passing at least one target gives KEEP, passing none gives WEAK, and a correlation above 0.9 with something already on the shortlist downgrades KEEP to KEEP ONE.

| Test | Passes when | Threshold set in |
|---|---|---|
| Leads the target | peak \|correlation\| >= 0.3 at a positive lead | config.LEAD_CORR |
| Beats the AR benchmark | out-of-sample RMSE ratio < 1.0 at one or more horizons | relationships.oos_gain (fixed at 1.0) |
| Granger causality | lowest p-value across the tested lags < 0.05 | relationships.granger (fixed at 0.05) |

| Target | Leads | Beats AR benchmark | Granger | Result |
|---|---|---|---|---|
| Total CPI inflation, y/y % | no — ρ=-0.13 at lead -4 | no — | no — | fail |
| CPI-trim, y/y % | no — ρ=-0.09 at lead -3 | no — | no — | fail |
| Monthly real GDP by industry, y/y % | no — ρ=0.33 at lead 0 | no — | no — | fail |
| Unemployment rate (SA) | yes — ρ=0.35 at lead 2 | no — | no — | **PASS** |
| Target for the overnight rate | no — ρ=0.10 at lead -1 | no — | no — | fail |

Passed 1 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** Prices of new condominium apartments across nine census metropolitan areas, composite. Quarterly from 2017 only.

**Channel.** Condominium prices track urban housing demand and investor activity. The sample is too short for a reliable signal; it is screened to record that, not because it can enter the model.

**Typical lead.** As for new-house prices, 1 to 4 quarters, but with only nine years of data.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected +, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.075 at h=1), so the data say nothing reliable about direction. Theory expects a positive sign: higher new-unit prices raise replacement cost and signal demand.
- The correlation peaks with the target 4 quarters ahead (ρ = -0.13): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.185 and 0.208 (latest -0.145) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected +, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.458 at h=1), so the data say nothing reliable about direction. Theory expects a positive sign: replacement cost is a core component.
- The correlation peaks with the target 3 quarters ahead (ρ = -0.09): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.303 and 0.132 (latest -0.194) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected +, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.134 at h=3), so the data say nothing reliable about direction. Theory expects a positive sign: condominium construction is a large part of urban residential investment.
- The correlation peaks in the same period (ρ = 0.33): the variable moves with the target, which helps nowcast it more than forecast it.
- The 5-year rolling correlation swings between -0.239 and 0.622 (latest -0.239) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected -, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.122 at h=1), so the data say nothing reliable about direction. Theory expects a negative sign: construction employment follows the condominium cycle.
- The correlation peaks with the variable 2 quarters ahead (ρ = 0.35), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.454 and 0.259 (latest 0.059) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.061 at h=3), so the data say nothing reliable about direction. Theory expects a positive sign: the Bank leans against housing-led demand.
- The correlation peaks with the target 1 quarter ahead (ρ = 0.10): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.035 and 0.247 (latest 0.153) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (second difference), a shock fades by half in 0.1 quarters. That is fast: period-to-period moves are mostly noise, and the information is in the cumulated change, not the latest print.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 38 |
| Span | 2017-01-01 → 2026-04-01 |
| Frequency | quarterly (median gap 91.0 days) |
| Missing periods | 0 |
| Gaps | 0 |
| Duplicate dates | 0 |
| Longest flat run | 1 |
| Last observation | 2026-04-01 (2.0 periods ago) |
| Publication lag | 121 days |

## 2. Transform choice

Transforms defined for this series: `level`, `log`, `diff`, `log_diff`, `pct`, `saar`, `yoy`, `diff2`.

Analysis below uses **`diff2`** (second difference).

## 3. Stationarity and order of integration

**I(2)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.2389 | no | 0.0126 | non-stationary (both tests agree) |
| `diff` | 0.0003 | yes | 0.0197 | conflicting (ADF says stationary, KPSS disagrees) — likely trend-stationary or near-unit-root |
| `diff2` | 0.0013 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.078 |
| Trend strength | 0.981 |
| Seasonal dummy F-test p | 0.9118 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.004 |
| Shock half-life | 0.1 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0062 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 38 | 118.308 | 10.203 | 95.400 | 122.200 | 128.600 | -0.77 |
| pre-2020 | 12 | 104.475 | 4.427 | 95.400 | 104.900 | 110.600 | -0.73 |
| 2020-2021 | 8 | 121.150 | 2.909 | 117.100 | 120.000 | 126.300 | 0.57 |
| post-2022 | 18 | 126.267 | 2.114 | 121.500 | 126.750 | 128.600 | -0.97 |

### `diff2`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 36 | -0.094 | 1.810 | -3.900 | -0.100 | 5.100 | 0.35 |
| pre-2020 | 10 | 0.120 | 2.448 | -3.900 | -0.250 | 5.100 | 0.47 |
| 2020-2021 | 8 | -0.200 | 2.198 | -3.600 | -0.050 | 2.800 | -0.26 |
| post-2022 | 18 | -0.167 | 1.243 | -2.200 | -0.200 | 2.300 | 0.42 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

0 observations (0.00%) exceed a robust z-score of 4.0 using median/MAD.

CUSUM test on recursive residuals: p = 0.9919 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | not enough observations on one side of the break |  |  |
| COVID-19 shock | 1.17 | 0.3227 | no |
| 2022 tightening cycle | 1.42 | 0.2568 | no |

**no break detected at the tested dates**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | -4 | -0.131 | 0.070 | — | — |
| CPI-trim, y/y % | -3 | -0.089 | -0.037 | — | — |
| Monthly real GDP by industry, y/y % | 0 | 0.330 | 0.330 | — | — |
| Unemployment rate (SA) | 2 | 0.348 | -0.294 | — | — |
| Target for the overnight rate | -1 | 0.097 | 0.091 | — | — |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.13 (lags by 4 periods); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at quarterly frequency · 36 overlapping observations (2017-07-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.814 | 0.822 | 0.008 | -1.78 | — |
| 3 | 0.263 | 0.273 | 0.010 | -0.82 | — |
| 6 | 0.012 | 0.015 | 0.003 | 0.72 | — |
| 12 | only 25 usable observations |  |  |  |  |

Rolling 5-year correlation ranges -0.185 to 0.208 (latest -0.145) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.09 (lags by 3 periods); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet CPI_TRIM · aligned at quarterly frequency · 36 overlapping observations (2017-07-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.888 | 0.888 | 0.001 | -0.74 | — |
| 3 | 0.393 | 0.393 | 0.000 | -0.02 | — |
| 6 | 0.016 | 0.016 | 0.000 | 0.20 | — |
| 12 | only 25 usable observations |  |  |  |  |

Rolling 5-year correlation ranges -0.303 to 0.132 (latest -0.194) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.33 (moves contemporaneously with periods); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at quarterly frequency · 36 overlapping observations (2017-07-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.273 | 0.327 | 0.054 | -1.29 | — |
| 3 | 0.000 | 0.050 | 0.050 | -1.50 | — |
| 6 | 0.047 | 0.148 | 0.102 | 1.40 | — |
| 12 | only 25 usable observations |  |  |  |  |

Rolling 5-year correlation ranges -0.239 to 0.622 (latest -0.239) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.35 (leads by 2 periods); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at quarterly frequency · 36 overlapping observations (2017-07-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.412 | 0.492 | 0.080 | 1.55 | — |
| 3 | 0.057 | 0.077 | 0.020 | 0.96 | — |
| 6 | 0.074 | 0.075 | 0.001 | 0.46 | — |
| 12 | only 25 usable observations |  |  |  |  |

Rolling 5-year correlation ranges -0.454 to 0.259 (latest 0.059) — unstable.


### Target for the overnight rate

peak |ρ| = 0.10 (lags by 1 periods); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet V39079 · aligned at quarterly frequency · 36 overlapping observations (2017-07-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.914 | 0.918 | 0.005 | -1.63 | — |
| 3 | 0.503 | 0.524 | 0.021 | -1.87 | — |
| 6 | 0.039 | 0.040 | 0.001 | -0.18 | — |
| 12 | only 26 usable observations |  |  |  |  |

Rolling 5-year correlation ranges -0.035 to 0.247 (latest 0.153) — unstable.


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
