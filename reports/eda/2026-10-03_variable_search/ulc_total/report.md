# EDA — ULC_TOTAL

*Generated 2026-10-03T10:24:16 · Bank of Canada Valet · INDINF_ULCTE_Q*

> Unit labour costs - Total economy (labour income/GDP at market prices)

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Total CPI inflation, y/y %**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 2 marginal passes (Total CPI inflation, y/y %; CPI-trim, y/y %), 3 fails (Monthly real GDP by industry, y/y %; Unemployment rate (SA); Target for the overnight rate). Every pass is marginal, so this is the weakest kind of KEEP.

*Why:* Passes for 2 of 5 target(s). Marginal for Total CPI inflation, y/y %: the pass rests only on an RMSE gain under 2%, so it would not survive a stricter gate. Marginal for CPI-trim, y/y %: the pass rests only on Granger, so it would not survive a stricter gate. Fails all three tests for Monthly real GDP by industry, y/y %; Unemployment rate (SA); Target for the overnight rate. Every pass is marginal, so treat this KEEP as provisional.

|  |  |
|---|---|
| Enter the model as | `diff` — first difference |
| Why | already expressed as a rate and I(1) in levels; the first difference is the change in percentage points, which is how the Bank discusses it |
| Series read as | percent (forced by --units percent) |
| Order of integration | I(1) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | quarterly |
| History | 36.2 years (1990-01-01 → 2026-04-01, n=146) |

**Strengths**

- beats the AR benchmark for Total CPI inflation, y/y % at h=[1]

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
| Total CPI inflation, y/y % | no — ρ=-0.18 at lead -7 | yes — best ratio 0.997 (h=[1]) | no — p=0.0510 at lag 5 | PASS (marginal) |
| CPI-trim, y/y % | no — ρ=-0.11 at lead -9 | no — best ratio 1.005 | yes — p=0.0361 at lag 8 | PASS (marginal) |
| Monthly real GDP by industry, y/y % | no — ρ=0.41 at lead -1 | no — best ratio 1.006 | no — p=0.0612 at lag 12 | fail |
| Unemployment rate (SA) | no — ρ=-0.19 at lead -1 | no — best ratio 1.005 | no — p=0.2582 at lag 1 | fail |
| Target for the overnight rate | no — ρ=-0.17 at lead -5 | no — best ratio 1.006 | no — p=0.4851 at lag 2 | fail |

Passed 2 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** Labour income divided by GDP at market prices, year-over-year growth, quarterly from 1981, as published in the Bank's indicators of capacity and inflation pressures.

**Channel.** As for the business-sector measure: wages net of productivity, the cost that firms pass on. Covers the whole economy including the public sector.

**Typical lead.** Passes into core prices over 2 to 4 quarters.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected +, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.060 at h=1), so the data say nothing reliable about direction. Theory expects a positive sign: higher unit costs are passed on to prices.
- The correlation peaks with the target 7 quarters ahead (ρ = -0.18): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.468 and 0.603 (latest 0.029) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected +, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.396 at h=3), so the data say nothing reliable about direction. Theory expects a positive sign: unit labour costs drive service prices in core.
- The correlation peaks with the target 9 quarters ahead (ρ = -0.11): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.478 and 0.492 (latest -0.049) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected -, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.201 at h=12), so the data say nothing reliable about direction. Theory expects a negative sign: unit costs rise when output falls faster than employment.
- The correlation peaks with the target 1 quarter ahead (ρ = 0.41): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.377 and 0.594 (latest 0.036) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected ?, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.202 at h=1), so the data say nothing reliable about direction.
- The correlation peaks with the target 1 quarter ahead (ρ = -0.19): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.594 and 0.358 (latest 0.078) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.409 at h=3), so the data say nothing reliable about direction. Theory expects a positive sign: the Bank watches unit labour costs as the measure of second-round pressure.
- The correlation peaks with the target 5 quarters ahead (ρ = -0.17): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.39 and 0.4 (latest -0.301) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (first difference), a shock fades by half in 0.2 quarters. That is fast: period-to-period moves are mostly noise, and the information is in the cumulated change, not the latest print.
- Its dynamics shift at COVID-19 shock (Chow test, 5%). Evidence from before the break may not describe today's economy, so lean on the post-break sample when defending the relationship.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 146 |
| Span | 1990-01-01 → 2026-04-01 |
| Frequency | quarterly (median gap 91.0 days) |
| Missing periods | 0 |
| Gaps | 0 |
| Duplicate dates | 0 |
| Longest flat run | 1 |
| Last observation | 2026-04-01 (2.0 periods ago) |
| Publication lag | — |

## 2. Transform choice

Transforms defined for this series: `level`, `diff`, `pct`, `yoy`, `diff2`.

Analysis below uses **`diff`** (first difference).

## 3. Stationarity and order of integration

**I(1)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.0669 | no | 0.1000 | conflicting (ADF says unit root, KPSS says stationary) — treat as borderline |
| `diff` | 0.0007 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.000 |
| Trend strength | 0.863 |
| Seasonal dummy F-test p | 0.9962 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.011 |
| Shock half-life | 0.2 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0000 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 146 | 2.175 | 1.804 | -2.400 | 2.100 | 6.800 | -0.08 |
| pre-2020 | 120 | 1.853 | 1.756 | -2.400 | 1.850 | 6.800 | 0.07 |
| 2020-2021 | 8 | 3.638 | 1.160 | 1.800 | 3.550 | 6.000 | 0.68 |
| post-2022 | 18 | 3.672 | 1.228 | 1.600 | 3.500 | 5.800 | 0.02 |

### `diff`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 145 | -0.012 | 0.918 | -3.200 | 0.100 | 2.700 | -0.06 |
| pre-2020 | 119 | -0.018 | 0.855 | -3.200 | 0.100 | 2.500 | -0.35 |
| 2020-2021 | 8 | 0.088 | 1.681 | -2.300 | -0.250 | 2.700 | 0.33 |
| post-2022 | 18 | -0.017 | 0.948 | -1.400 | -0.300 | 1.600 | 0.38 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

0 observations (0.00%) exceed a robust z-score of 4.0 using median/MAD.

CUSUM test on recursive residuals: p = 0.7748 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 0.34 | 0.7146 | no |
| COVID-19 shock | 3.22 | 0.0428 | yes |
| 2022 tightening cycle | 0.40 | 0.6729 | no |

**structural break indicated at: COVID-19 shock**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | -7 | -0.180 | 0.038 | 0.0510 | 0.9968 @ h=1 |
| CPI-trim, y/y % | -9 | -0.110 | -0.026 | 0.0361 | 1.005 @ h=3 |
| Monthly real GDP by industry, y/y % | -1 | 0.407 | -0.008 | 0.0612 | 1.006 @ h=6 |
| Unemployment rate (SA) | -1 | -0.189 | -0.093 | 0.2582 | 1.0052 @ h=1 |
| Target for the overnight rate | -5 | -0.168 | -0.028 | 0.4851 | 1.0062 @ h=1 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.18 (lags by 7 periods); no Granger causality (best p=0.051); beats the AR benchmark out-of-sample at h=[1]; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at quarterly frequency · 126 overlapping observations (1995-01-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.728 | 0.733 | 0.005 | 1.88 | 0.997 |
| 3 | 0.204 | 0.207 | 0.003 | 0.65 | 1.008 |
| 6 | 0.004 | 0.011 | 0.007 | -1.29 | 1.012 |
| 12 | 0.003 | 0.003 | 0.000 | 0.20 | 1.008 |

Rolling 5-year correlation ranges -0.468 to 0.603 (latest 0.029) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.11 (lags by 9 periods); Granger-causes at lag 8 (p=0.0361); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet CPI_TRIM · aligned at quarterly frequency · 126 overlapping observations (1995-01-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.913 | 0.913 | 0.000 | 0.52 | 1.008 |
| 3 | 0.554 | 0.557 | 0.003 | 0.85 | 1.005 |
| 6 | 0.214 | 0.215 | 0.000 | 0.21 | 1.011 |
| 12 | 0.045 | 0.045 | 0.000 | 0.06 | 1.006 |

Rolling 5-year correlation ranges -0.478 to 0.492 (latest -0.049) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.41 (lags by 1 periods); no Granger causality (best p=0.0612); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at quarterly frequency · 114 overlapping observations (1998-01-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.429 | 0.431 | 0.002 | 1.00 | 1.020 |
| 3 | 0.020 | 0.041 | 0.021 | -1.25 | 1.014 |
| 6 | 0.021 | 0.021 | 0.000 | -0.14 | 1.006 |
| 12 | 0.001 | 0.017 | 0.015 | -1.28 | 1.015 |

Rolling 5-year correlation ranges -0.377 to 0.594 (latest 0.036) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.19 (lags by 1 periods); no Granger causality (best p=0.2582); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at quarterly frequency · 145 overlapping observations (1990-04-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.816 | 0.817 | 0.002 | -1.28 | 1.005 |
| 3 | 0.571 | 0.574 | 0.003 | -1.11 | 1.006 |
| 6 | 0.303 | 0.306 | 0.003 | -1.00 | 1.007 |
| 12 | 0.158 | 0.158 | 0.000 | -0.11 | 1.015 |

Rolling 5-year correlation ranges -0.594 to 0.358 (latest 0.078) — unstable.


### Target for the overnight rate

peak |ρ| = 0.17 (lags by 5 periods); no Granger causality (best p=0.4851); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet V39079 · aligned at quarterly frequency · 69 overlapping observations (2009-04-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.935 | 0.936 | 0.000 | 0.48 | 1.006 |
| 3 | 0.616 | 0.618 | 0.002 | 0.82 | 1.007 |
| 6 | 0.158 | 0.160 | 0.002 | 0.61 | 1.013 |
| 12 | 0.000 | 0.000 | 0.000 | 0.19 | — |

Rolling 5-year correlation ranges -0.39 to 0.4 (latest -0.301) — unstable.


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
