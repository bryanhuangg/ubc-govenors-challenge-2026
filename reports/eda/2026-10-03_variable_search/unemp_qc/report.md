# EDA — UNEMP_QC

*Generated 2026-10-03T10:21:08 · Statistics Canada · v2063760 (table 14100287)*

> Quebec;Unemployment rate;Total - Gender;15 years and over;Estimate;Seasonally adjusted

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Target for the overnight rate, Total CPI inflation, y/y %, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 5 marginal passes (Total CPI inflation, y/y %; CPI-trim, y/y %; Monthly real GDP by industry, y/y %; Unemployment rate (SA); Target for the overnight rate). Every pass is marginal, so this is the weakest kind of KEEP.

*Why:* Passes for 5 of 5 target(s). Marginal for Total CPI inflation, y/y %: the pass rests only on Granger, so it would not survive a stricter gate. Marginal for CPI-trim, y/y %: the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate. Marginal for Monthly real GDP by industry, y/y %: the pass rests only on Granger, so it would not survive a stricter gate. Marginal for Unemployment rate (SA): the pass rests only on Granger, so it would not survive a stricter gate. Marginal for Target for the overnight rate: the pass rests only on Granger, so it would not survive a stricter gate. Every pass is marginal, so treat this KEEP as provisional.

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

- beats the AR benchmark for CPI-trim, y/y % at h=[1, 3, 6, 12]

**Red flags**

- 2.1% of observations are outliers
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
| Total CPI inflation, y/y % | no — ρ=-0.11 at lead 9 | no — best ratio 1.002 | yes — p=0.0495 at lag 1 | PASS (marginal) |
| CPI-trim, y/y % | no — ρ=-0.05 at lead 11 | yes — best ratio 0.996 (h=[1, 3, 6, 12]) | yes — p=0.0224 at lag 1 | PASS (marginal) |
| Monthly real GDP by industry, y/y % | no — ρ=-0.28 at lead 10 | no — best ratio 1.019 | yes — p=0.0000 at lag 10 | PASS (marginal) |
| Unemployment rate (SA) | no — ρ=-0.15 at lead -2 | no — best ratio 1.013 | yes — p=0.0000 at lag 1 | PASS (marginal) |
| Target for the overnight rate | no — ρ=0.10 at lead -2 | no — best ratio 1.001 | yes — p=0.0001 at lag 2 | PASS (marginal) |

Passed 5 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** Quebec unemployment rate, 15 and over, seasonally adjusted, monthly from 1976.

**Channel.** Quebec's labour market is the second largest and has tightened structurally relative to the rest of Canada, so its rate tracks demographic supply as much as demand. Same Phillips-curve channel to national inflation.

**Typical lead.** Slack feeds into core inflation over 2 to 6 quarters.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected -, observed -: matches)

- A rise in the variable is followed by a lower target 1 month later (HAC t = -2.63, p = 0.009), which is the sign theory expects: more slack weakens wage growth and pricing power.
- The correlation peaks with the variable 9 months ahead (ρ = -0.11), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.491 and 0.332 (latest -0.118) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected -, observed -: matches)

- A rise in the variable is followed by a lower target 1 month later (HAC t = -3.52, p = 0.000), which is the sign theory expects: core inflation responds to domestic slack.
- The correlation peaks with the variable 11 months ahead (ρ = -0.05), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.132 and 0.346 (latest -0.072) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected -, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.061 at h=12), so the data say nothing reliable about direction. Theory expects a negative sign: Okun's law: rising unemployment comes with weaker output.
- The correlation peaks with the variable 10 months ahead (ρ = -0.28), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.908 and 0.535 (latest -0.229) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 1 month later (HAC t = 2.54, p = 0.011), which is the sign theory expects: regional and national unemployment are persistent and move together.
- The correlation peaks with the target 2 months ahead (ρ = -0.15): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.694 and 0.835 (latest 0.061) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected -, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.120 at h=6), so the data say nothing reliable about direction. Theory expects a negative sign: the Bank cuts when slack opens up.
- The correlation peaks with the target 2 months ahead (ρ = 0.10): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.17 and 0.37 (latest 0.229) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (first difference), a shock fades by half in 0.2 months. That is fast: period-to-period moves are mostly noise, and the information is in the cumulated change, not the latest print.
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
| Longest flat run | 3 |
| Last observation | 2026-08-01 (2.0 periods ago) |
| Publication lag | 34 days |

## 2. Transform choice

Transforms defined for this series: `level`, `log`, `diff`, `log_diff`, `pct`, `saar`, `yoy`, `diff2`.

Analysis below uses **`diff`** (first difference).

## 3. Stationarity and order of integration

**I(1)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.4741 | no | 0.0100 | non-stationary (both tests agree) |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.010 |
| Trend strength | 0.889 |
| Seasonal dummy F-test p | 0.4079 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.031 |
| Shock half-life | 0.2 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0004 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 440 | 8.417 | 2.464 | 3.800 | 8.200 | 18.200 | 0.39 |
| pre-2020 | 360 | 9.004 | 2.126 | 4.600 | 8.500 | 14.300 | 0.37 |
| 2020-2021 | 24 | 7.546 | 3.155 | 4.500 | 6.700 | 18.200 | 2.01 |
| post-2022 | 56 | 5.020 | 0.666 | 3.800 | 5.100 | 6.200 | -0.07 |

### `diff`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 439 | -0.011 | 0.667 | -4.000 | 0.000 | 9.600 | 6.63 |
| pre-2020 | 359 | -0.015 | 0.345 | -0.900 | 0.000 | 1.800 | 0.46 |
| 2020-2021 | 24 | -0.017 | 2.526 | -4.000 | -0.350 | 9.600 | 2.35 |
| post-2022 | 56 | 0.018 | 0.306 | -0.700 | 0.000 | 0.800 | -0.04 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

9 observations (2.05%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 2020-04-01 | 9.600 | 32.38 |
| 2020-03-01 | 4.100 | 13.83 |
| 2020-05-01 | -4.000 | -13.49 |
| 2020-06-01 | -3.200 | -10.79 |
| 1992-11-01 | 1.800 | 6.07 |
| 2020-07-01 | -1.600 | -5.40 |
| 2021-02-01 | -1.600 | -5.40 |
| 2021-01-01 | 1.400 | 4.72 |
| 2020-09-01 | -1.200 | -4.05 |

CUSUM test on recursive residuals: p = 0.4831 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 2.65 | 0.0714 | no |
| COVID-19 shock | 4.00 | 0.0189 | yes |
| 2022 tightening cycle | 0.80 | 0.4481 | no |

**structural break indicated at: COVID-19 shock**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | 9 | -0.109 | -0.021 | 0.0495 | 1.0018 @ h=3 |
| CPI-trim, y/y % | 11 | -0.051 | 0.015 | 0.0224 | 0.9964 @ h=1 |
| Monthly real GDP by industry, y/y % | 10 | -0.278 | -0.176 | 0.0000 | 1.0191 @ h=6 |
| Unemployment rate (SA) | -2 | -0.155 | 0.049 | 0.0000 | 1.0127 @ h=12 |
| Target for the overnight rate | -2 | 0.100 | 0.043 | 0.0001 | 1.0011 @ h=12 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.11 (leads by 9 periods); Granger-causes at lag 1 (p=0.0495); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at monthly frequency · 380 overlapping observations (1995-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.887 | 0.888 | 0.001 | -2.63 | 1.003 |
| 3 | 0.654 | 0.654 | 0.001 | -1.32 | 1.002 |
| 6 | 0.379 | 0.382 | 0.003 | -1.50 | 1.002 |
| 12 | 0.047 | 0.049 | 0.002 | -0.75 | 1.002 |

Rolling 5-year correlation ranges -0.491 to 0.332 (latest -0.118) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.05 (leads by 11 periods); Granger-causes at lag 1 (p=0.0224); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: Valet CPI_TRIM · aligned at monthly frequency · 380 overlapping observations (1995-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.971 | 0.971 | 0.000 | -3.52 | 0.996 |
| 3 | 0.897 | 0.898 | 0.001 | -2.54 | 0.997 |
| 6 | 0.724 | 0.725 | 0.001 | -1.54 | 0.999 |
| 12 | 0.384 | 0.387 | 0.004 | -1.31 | 1.000 |

Rolling 5-year correlation ranges -0.132 to 0.346 (latest -0.072) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.28 (leads by 10 periods); Granger-causes at lag 10 (p=0.0); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at monthly frequency · 343 overlapping observations (1998-01-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.774 | 0.784 | 0.009 | -1.69 | 1.125 |
| 3 | 0.321 | 0.321 | 0.000 | 0.32 | 1.026 |
| 6 | 0.126 | 0.127 | 0.002 | -0.85 | 1.019 |
| 12 | 0.027 | 0.041 | 0.014 | 1.87 | 1.032 |

Rolling 5-year correlation ranges -0.908 to 0.535 (latest -0.229) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.15 (lags by 2 periods); Granger-causes at lag 1 (p=0.0); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at monthly frequency · 439 overlapping observations (1990-02-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.950 | 0.957 | 0.007 | 2.54 | 1.039 |
| 3 | 0.793 | 0.795 | 0.002 | 1.08 | 1.039 |
| 6 | 0.655 | 0.655 | 0.000 | 0.34 | 1.026 |
| 12 | 0.453 | 0.453 | 0.000 | 0.28 | 1.013 |

Rolling 5-year correlation ranges -0.694 to 0.835 (latest 0.061) — unstable.


### Target for the overnight rate

peak |ρ| = 0.10 (lags by 2 periods); Granger-causes at lag 2 (p=0.0001); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet V39079 · aligned at monthly frequency · 209 overlapping observations (2009-04-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.990 | 0.990 | 0.000 | -1.20 | 1.120 |
| 3 | 0.931 | 0.931 | 0.000 | -1.09 | 1.019 |
| 6 | 0.785 | 0.785 | 0.000 | -1.56 | 1.005 |
| 12 | 0.433 | 0.434 | 0.001 | -1.33 | 1.001 |

Rolling 5-year correlation ranges -0.17 to 0.37 (latest 0.229) — unstable.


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
