# EDA — LT_UNEMP_SHARE

*Generated 2026-10-03T10:25:46 · Statistics Canada · v1078668606 (table 14100342)*

> Canada;Percentage unemployed 27 weeks or more;15 years and over;Total - Gender;Estimate;Seasonally adjusted

## Verdict

**KEEP — informative for: Monthly real GDP by industry, y/y %, Target for the overnight rate, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 3 marginal passes (Monthly real GDP by industry, y/y %; Unemployment rate (SA); Target for the overnight rate), 2 fails (Total CPI inflation, y/y %; CPI-trim, y/y %). Every pass is marginal, so this is the weakest kind of KEEP.

*Why:* Passes for 3 of 5 target(s). Marginal for Monthly real GDP by industry, y/y %: the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate. Marginal for Unemployment rate (SA): the pass rests only on Granger, so it would not survive a stricter gate. Marginal for Target for the overnight rate: the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate. Fails all three tests for Total CPI inflation, y/y %; CPI-trim, y/y %. Every pass is marginal, so treat this KEEP as provisional.

|  |  |
|---|---|
| Enter the model as | `diff` — first difference |
| Why | already expressed as a rate and I(1) in levels; the first difference is the change in percentage points, which is how the Bank discusses it |
| Series read as | percent (forced by --units percent) |
| Order of integration | I(1) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | monthly |
| History | 36.6 years (1990-01-01 → 2026-08-01, n=440) |

**Strengths**

- beats the AR benchmark for Monthly real GDP by industry, y/y % at h=[1, 6]
- beats the AR benchmark for Target for the overnight rate at h=[6, 12]

**Red flags**

- structural break at COVID-19 shock — expect a Q&A question on this

### How this verdict was reached

A variable passes for a target when ANY of the three tests below holds. Passing at least one target gives KEEP, passing none gives WEAK, and a correlation above 0.9 with something already on the shortlist downgrades KEEP to KEEP ONE.

| Test | Passes when | Threshold set in |
|---|---|---|
| Leads the target | peak \|correlation\| >= 0.3 at a positive lead | config.LEAD_CORR |
| Beats the AR benchmark | out-of-sample RMSE ratio < 1.0 at one or more horizons | relationships.oos_gain (fixed at 1.0) |
| Granger causality | lowest p-value across the tested lags < 0.05 | relationships.granger (fixed at 0.05) |

| Target | Leads | Beats AR benchmark | Granger | Result |
|---|---|---|---|---|
| Total CPI inflation, y/y % | no — ρ=-0.20 at lead -2 | no — best ratio 1.002 | no — p=0.1455 at lag 4 | fail |
| CPI-trim, y/y % | no — ρ=-0.09 at lead 3 | no — best ratio 1.003 | no — p=0.0990 at lag 1 | fail |
| Monthly real GDP by industry, y/y % | no — ρ=-0.35 at lead -3 | yes — best ratio 0.994 (h=[1, 6]) | yes — p=0.0000 at lag 1 | PASS (marginal) |
| Unemployment rate (SA) | no — ρ=0.18 at lead -2 | no — best ratio 1.002 | yes — p=0.0004 at lag 1 | PASS (marginal) |
| Target for the overnight rate | no — ρ=0.14 at lead -12 | yes — best ratio 0.990 (h=[6, 12]) | yes — p=0.0355 at lag 2 | PASS (marginal) |

Passed 3 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** Long-term unemployed as a percent of all unemployed, 15 and over, seasonally adjusted, monthly from 1976.

**Channel.** Long spells erode skills and job attachment, so the long-term unemployed compete less for jobs and restrain wages less than the headline rate implies (hysteresis). A high share means measured slack overstates disinflationary pressure.

**Typical lead.** Rises a year or more after unemployment itself; its effect on wages is slow.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected ?, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.108 at h=3), so the data say nothing reliable about direction.
- The correlation peaks with the target 2 months ahead (ρ = -0.20): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.506 and 0.2 (latest -0.244) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected ?, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.129 at h=1), so the data say nothing reliable about direction.
- The correlation peaks with the variable 3 months ahead (ρ = -0.09), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.488 and 0.172 (latest -0.227) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected +, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.108 at h=1), so the data say nothing reliable about direction. Theory expects a positive sign: the share peaks well after the trough, when growth has already recovered.
- The correlation peaks with the target 3 months ahead (ρ = -0.35): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.493 and 0.408 (latest -0.302) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected -, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.249 at h=6), so the data say nothing reliable about direction. Theory expects a negative sign: the share peaks after unemployment does, so a high share means unemployment is already falling.
- The correlation peaks with the target 2 months ahead (ρ = 0.18): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.347 and 0.459 (latest 0.046) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.096 at h=6), so the data say nothing reliable about direction. Theory expects a positive sign: the share rises during recoveries, when the Bank is already raising rates again.
- The correlation peaks with the target 12 months ahead (ρ = 0.14): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.283 and 0.345 (latest 0.321) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (first difference), a shock fades by half in 0.3 months. That is fast: period-to-period moves are mostly noise, and the information is in the cumulated change, not the latest print.
- Its dynamics shift at COVID-19 shock (Chow test, 5%). Evidence from before the break may not describe today's economy, so lean on the post-break sample when defending the relationship.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 440 |
| Span | 1990-01-01 → 2026-08-01 |
| Frequency | monthly (median gap 31.0 days) |
| Missing periods | 0 |
| Gaps | 0 |
| Duplicate dates | 0 |
| Longest flat run | 2 |
| Last observation | 2026-08-01 (2.0 periods ago) |
| Publication lag | 34 days |

## 2. Transform choice

Transforms defined for this series: `level`, `log`, `diff`, `log_diff`, `pct`, `saar`, `yoy`, `diff2`.

Analysis below uses **`diff`** (first difference).

## 3. Stationarity and order of integration

**I(1)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.0919 | no | 0.0100 | non-stationary (both tests agree) |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.001 |
| Trend strength | 0.906 |
| Seasonal dummy F-test p | 0.6166 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | -0.082 |
| Shock half-life | 0.3 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0841 |
| Serially correlated | no |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 440 | 19.772 | 5.106 | 5.500 | 19.000 | 31.900 | 0.50 |
| pre-2020 | 360 | 19.773 | 5.032 | 11.500 | 19.000 | 31.900 | 0.71 |
| 2020-2021 | 24 | 21.054 | 8.511 | 5.500 | 24.000 | 30.500 | -0.64 |
| post-2022 | 56 | 19.213 | 3.391 | 13.900 | 18.700 | 25.400 | -0.01 |

### `diff`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 439 | 0.013 | 1.138 | -5.800 | 0.000 | 5.700 | -0.05 |
| pre-2020 | 359 | -0.011 | 0.948 | -4.200 | 0.000 | 2.900 | -0.14 |
| 2020-2021 | 24 | 0.392 | 2.660 | -5.800 | 0.450 | 5.700 | -0.22 |
| post-2022 | 56 | 0.007 | 1.198 | -4.600 | 0.000 | 3.500 | -0.61 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

8 observations (1.82%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 2020-03-01 | -5.800 | -6.52 |
| 2020-10-01 | 5.700 | 6.41 |
| 2020-09-01 | 5.100 | 5.73 |
| 2022-01-01 | -4.600 | -5.17 |
| 2021-11-01 | -4.200 | -4.72 |
| 2018-01-01 | -4.200 | -4.72 |
| 2020-07-01 | 3.800 | 4.27 |
| 2020-04-01 | -3.700 | -4.16 |

CUSUM test on recursive residuals: p = 0.5615 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 1.24 | 0.2920 | no |
| COVID-19 shock | 14.89 | 0.0000 | yes |
| 2022 tightening cycle | 2.91 | 0.0554 | no |

**structural break indicated at: COVID-19 shock**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | -2 | -0.201 | -0.142 | 0.1455 | 1.0015 @ h=3 |
| CPI-trim, y/y % | 3 | -0.085 | -0.068 | 0.0990 | 1.0033 @ h=3 |
| Monthly real GDP by industry, y/y % | -3 | -0.350 | -0.143 | 0.0000 | 0.994 @ h=1 |
| Unemployment rate (SA) | -2 | 0.184 | 0.086 | 0.0004 | 1.0015 @ h=6 |
| Target for the overnight rate | -12 | 0.138 | 0.004 | 0.0355 | 0.9899 @ h=12 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.20 (lags by 2 periods); no Granger causality (best p=0.1455); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at monthly frequency · 380 overlapping observations (1995-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.887 | 0.887 | 0.000 | -0.51 | 1.005 |
| 3 | 0.654 | 0.656 | 0.002 | -1.61 | 1.002 |
| 6 | 0.379 | 0.379 | 0.000 | 0.20 | 1.005 |
| 12 | 0.047 | 0.050 | 0.003 | 0.60 | 1.003 |

Rolling 5-year correlation ranges -0.506 to 0.2 (latest -0.244) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.09 (leads by 3 periods); no Granger causality (best p=0.099); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet CPI_TRIM · aligned at monthly frequency · 380 overlapping observations (1995-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.971 | 0.971 | 0.000 | -1.52 | 1.004 |
| 3 | 0.897 | 0.897 | 0.001 | -0.93 | 1.003 |
| 6 | 0.724 | 0.724 | 0.001 | -0.49 | 1.004 |
| 12 | 0.384 | 0.386 | 0.002 | 0.50 | 1.004 |

Rolling 5-year correlation ranges -0.488 to 0.172 (latest -0.227) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.35 (lags by 3 periods); Granger-causes at lag 1 (p=0.0); beats the AR benchmark out-of-sample at h=[1, 6]; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at monthly frequency · 343 overlapping observations (1998-01-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.774 | 0.786 | 0.012 | 1.61 | 0.994 |
| 3 | 0.321 | 0.321 | 0.000 | 0.17 | 1.004 |
| 6 | 0.126 | 0.151 | 0.025 | 1.32 | 0.996 |
| 12 | 0.027 | 0.028 | 0.000 | -0.18 | 1.007 |

Rolling 5-year correlation ranges -0.493 to 0.408 (latest -0.302) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.18 (lags by 2 periods); Granger-causes at lag 1 (p=0.0004); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at monthly frequency · 439 overlapping observations (1990-02-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.950 | 0.952 | 0.001 | -0.98 | 1.010 |
| 3 | 0.793 | 0.793 | 0.000 | 0.32 | 1.007 |
| 6 | 0.655 | 0.656 | 0.001 | 1.15 | 1.002 |
| 12 | 0.453 | 0.453 | 0.000 | -0.11 | 1.004 |

Rolling 5-year correlation ranges -0.347 to 0.459 (latest 0.046) — unstable.


### Target for the overnight rate

peak |ρ| = 0.14 (lags by 12 periods); Granger-causes at lag 2 (p=0.0355); beats the AR benchmark out-of-sample at h=[6, 12]; relationship unstable over time

Source: Valet V39079 · aligned at monthly frequency · 209 overlapping observations (2009-04-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.990 | 0.990 | 0.000 | 0.15 | 1.015 |
| 3 | 0.931 | 0.931 | 0.001 | -1.27 | 1.001 |
| 6 | 0.785 | 0.788 | 0.004 | -1.66 | 0.996 |
| 12 | 0.433 | 0.451 | 0.018 | -1.43 | 0.990 |

Rolling 5-year correlation ranges -0.283 to 0.345 (latest 0.321) — unstable.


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
