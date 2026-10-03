# EDA — PPI_TOTAL_MFG

*Generated 2026-10-03T10:20:09 · FRED · CANPIEAMP01GPQ*

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Target for the overnight rate, Total CPI inflation, y/y %, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 4 clear passes (Total CPI inflation, y/y %; CPI-trim, y/y %; Monthly real GDP by industry, y/y %; Target for the overnight rate), 1 marginal pass (Unemployment rate (SA)).

*Why:* Passes for 5 of 5 target(s). Strongest evidence is for CPI-trim, y/y %: it leads it by 2 quarters with |ρ| = 0.51, above the 0.3 floor; it beats the AR benchmark out of sample at h=[1, 3, 6] (best RMSE ratio 0.833, a 16.7% gain); it Granger-causes it (p = 0.0000 at lag 1). Also a clear pass for Total CPI inflation, y/y %; Monthly real GDP by industry, y/y %; Target for the overnight rate. Marginal for Unemployment rate (SA): the pass rests only on an RMSE gain under 2%, so it would not survive a stricter gate.

|  |  |
|---|---|
| Enter the model as | `level` — level |
| Why | already stationary in levels |
| Series read as | percent (forced by --units percent) |
| Order of integration | I(0) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | quarterly |
| History | 32.7 years (1990-01-01 → 2022-10-01, n=132) |

**Strengths**

- leads Total CPI inflation, y/y % by 2 periods (|ρ|=0.58)
- beats the AR benchmark for Total CPI inflation, y/y % at h=[1, 3, 6]
- leads CPI-trim, y/y % by 2 periods (|ρ|=0.51)
- beats the AR benchmark for CPI-trim, y/y % at h=[1, 3, 6]
- leads Monthly real GDP by industry, y/y % by 1 periods (|ρ|=0.43)
- beats the AR benchmark for Monthly real GDP by industry, y/y % at h=[1, 3]
- beats the AR benchmark for Unemployment rate (SA) at h=[1, 3, 6]
- leads Target for the overnight rate by 6 periods (|ρ|=0.64)

**Red flags**

- last observation is 16.1 periods old — check if discontinued
- 3.0% of observations are outliers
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
| Total CPI inflation, y/y % | yes — ρ=0.58 at lead 2 | yes — best ratio 0.876 (h=[1, 3, 6]) | yes — p=0.0000 at lag 1 | **PASS** |
| CPI-trim, y/y % | yes — ρ=0.51 at lead 2 | yes — best ratio 0.833 (h=[1, 3, 6]) | yes — p=0.0000 at lag 1 | **PASS** |
| Monthly real GDP by industry, y/y % | yes — ρ=0.43 at lead 1 | yes — best ratio 0.990 (h=[1, 3]) | yes — p=0.0049 at lag 1 | **PASS** |
| Unemployment rate (SA) | no — ρ=0.27 at lead -3 | yes — best ratio 0.993 (h=[1, 3, 6]) | no — p=0.0690 at lag 1 | PASS (marginal) |
| Target for the overnight rate | yes — ρ=0.64 at lead 6 | no — | no — | **PASS** |

Passed 5 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** OECD measure of Canadian manufacturing producer prices, total, already expressed as quarter-on-quarter growth in percent. On FRED; the series ends in 2022.

**Channel.** As for the IPPI: factory-gate cost pressure ahead of consumer goods prices. Discontinued, so it cannot be used in a live forecast.

**Typical lead.** 1 to 3 quarters to goods prices.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 1 quarter later (HAC t = 4.97, p = 0.000), which is the sign theory expects: factory-gate price increases pass to consumer goods prices.
- The correlation peaks with the variable 2 quarters ahead (ρ = 0.58), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.359 and 0.597 (latest 0.208) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 1 quarter later (HAC t = 5.67, p = 0.000), which is the sign theory expects: cost pass-through reaches core goods with a lag.
- The correlation peaks with the variable 2 quarters ahead (ρ = 0.51), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.554 and 0.603 (latest 0.175) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected ?, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.066 at h=1), so the data say nothing reliable about direction.
- The correlation peaks with the variable 1 quarter ahead (ρ = 0.43), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.231 and 0.653 (latest 0.451) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected ?, observed -: ambiguous)

- A rise in the variable is followed by a lower target 1 quarter later (HAC t = -2.69, p = 0.007). Theory is ambiguous here: strong demand lowers unemployment while a cost shock raises it. The data side with the negative channel over this sample.
- The correlation peaks with the target 3 quarters ahead (ρ = 0.27): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.592 and 0.605 (latest 0.008) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 6 quarters later (HAC t = 3.82, p = 0.000), which is the sign theory expects: cost pressure that threatens to pass into consumer prices invites tightening.
- The correlation peaks with the variable 6 quarters ahead (ρ = 0.64), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.613 and 0.3 (latest -0.496) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (level), a shock fades by half in 0.6 quarters. That is fast: period-to-period moves are mostly noise, and the information is in the cumulated change, not the latest print.
- Its dynamics shift at COVID-19 shock (Chow test, 5%). Evidence from before the break may not describe today's economy, so lean on the post-break sample when defending the relationship.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 132 |
| Span | 1990-01-01 → 2022-10-01 |
| Frequency | quarterly (median gap 91.0 days) |
| Missing periods | 0 |
| Gaps | 0 |
| Duplicate dates | 0 |
| Longest flat run | 0 |
| Last observation | 2022-10-01 (16.1 periods ago) |
| Publication lag | — |

## 2. Transform choice

Transforms defined for this series: `level`, `diff`, `pct`, `yoy`, `diff2`.

Analysis below uses **`level`** (level).

## 3. Stationarity and order of integration

**I(0)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.0189 | yes | 0.1000 | stationary (both tests agree) |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.248 |
| Trend strength | 0.362 |
| Seasonal dummy F-test p | 0.0027 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.302 |
| Shock half-life | 0.6 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0140 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 132 | 0.592 | 1.647 | -3.542 | 0.387 | 6.357 | 0.73 |
| pre-2020 | 120 | 0.435 | 1.328 | -3.542 | 0.340 | 4.377 | -0.01 |
| 2020-2021 | 8 | 2.124 | 2.808 | -2.007 | 1.758 | 6.357 | 0.26 |
| post-2022 | 4 | — | — | — | — | — | — |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

4 observations (3.03%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 2021-04-01 | 6.357 | 5.25 |
| 2022-01-01 | 6.084 | 5.01 |
| 2021-01-01 | 5.733 | 4.70 |
| 2022-04-01 | 5.308 | 4.33 |

CUSUM test on recursive residuals: p = 0.3854 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 0.04 | 0.9604 | no |
| COVID-19 shock | 4.72 | 0.0105 | yes |
| 2022 tightening cycle | not enough observations on one side of the break |  |  |

**structural break indicated at: COVID-19 shock**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | 2 | 0.583 | 0.251 | 0.0000 | 0.8765 @ h=1 |
| CPI-trim, y/y % | 2 | 0.512 | 0.171 | 0.0000 | 0.833 @ h=1 |
| Monthly real GDP by industry, y/y % | 1 | 0.428 | 0.349 | 0.0049 | 0.9901 @ h=1 |
| Unemployment rate (SA) | -3 | 0.271 | -0.030 | 0.0690 | 0.9925 @ h=6 |
| Target for the overnight rate | 6 | 0.639 | -0.253 | — | — |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.58 (leads by 2 periods); Granger-causes at lag 1 (p=0.0); beats the AR benchmark out-of-sample at h=[1, 3, 6]; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at quarterly frequency · 112 overlapping observations (1995-01-01 → 2022-10-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.733 | 0.792 | 0.060 | 4.97 | 0.876 |
| 3 | 0.201 | 0.343 | 0.142 | 3.51 | 0.906 |
| 6 | 0.005 | 0.080 | 0.075 | 1.41 | 0.981 |
| 12 | 0.002 | 0.003 | 0.001 | -0.39 | 1.006 |

Rolling 5-year correlation ranges -0.359 to 0.597 (latest 0.208) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.51 (leads by 2 periods); Granger-causes at lag 1 (p=0.0); beats the AR benchmark out-of-sample at h=[1, 3, 6]; relationship unstable over time

Source: Valet CPI_TRIM · aligned at quarterly frequency · 112 overlapping observations (1995-01-01 → 2022-10-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.914 | 0.940 | 0.026 | 5.67 | 0.833 |
| 3 | 0.538 | 0.651 | 0.113 | 4.21 | 0.871 |
| 6 | 0.190 | 0.269 | 0.079 | 1.73 | 0.970 |
| 12 | 0.054 | 0.054 | 0.001 | 0.29 | 1.006 |

Rolling 5-year correlation ranges -0.554 to 0.603 (latest 0.175) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.43 (leads by 1 periods); Granger-causes at lag 1 (p=0.0049); beats the AR benchmark out-of-sample at h=[1, 3]; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at quarterly frequency · 100 overlapping observations (1998-01-01 → 2022-10-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.426 | 0.472 | 0.046 | 1.84 | 0.990 |
| 3 | 0.019 | 0.064 | 0.046 | 1.47 | 0.992 |
| 6 | 0.022 | 0.024 | 0.003 | 0.49 | 1.010 |
| 12 | 0.001 | 0.001 | 0.000 | 0.10 | 1.015 |

Rolling 5-year correlation ranges -0.231 to 0.653 (latest 0.451) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.27 (lags by 3 periods); no Granger causality (best p=0.069); beats the AR benchmark out-of-sample at h=[1, 3, 6]; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at quarterly frequency · 132 overlapping observations (1990-01-01 → 2022-10-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.801 | 0.806 | 0.005 | -2.69 | 0.995 |
| 3 | 0.550 | 0.570 | 0.020 | -2.00 | 0.993 |
| 6 | 0.284 | 0.313 | 0.029 | -1.87 | 0.993 |
| 12 | 0.143 | 0.143 | 0.000 | 0.12 | 1.011 |

Rolling 5-year correlation ranges -0.592 to 0.605 (latest 0.008) — unstable.


### Target for the overnight rate

peak |ρ| = 0.64 (leads by 6 periods); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet V39079 · aligned at quarterly frequency · 55 overlapping observations (2009-04-01 → 2022-10-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.817 | 0.831 | 0.014 | 1.39 | — |
| 3 | 0.318 | 0.426 | 0.108 | 1.75 | — |
| 6 | 0.019 | 0.265 | 0.246 | 3.82 | — |
| 12 | 0.037 | 0.122 | 0.085 | 3.00 | — |

Rolling 5-year correlation ranges -0.613 to 0.3 (latest -0.496) — unstable.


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
