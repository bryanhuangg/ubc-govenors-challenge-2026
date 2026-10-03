# EDA — OUTPUT_GAP_EMF

*Generated 2026-10-03T10:17:31 · Bank of Canada Valet · INDINF_OUTGAPM_Q*

> Output gap (Extended multivariate filter) (%)

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Target for the overnight rate, Total CPI inflation, y/y %, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 5 clear passes (Total CPI inflation, y/y %; CPI-trim, y/y %; Monthly real GDP by industry, y/y %; Unemployment rate (SA); Target for the overnight rate).

*Why:* Passes for 5 of 5 target(s). Strongest evidence is for Target for the overnight rate: it leads it by 3 quarters with |ρ| = 0.46, above the 0.3 floor; it beats the AR benchmark out of sample at h=[3] (best RMSE ratio 0.983, a 1.7% gain); it Granger-causes it (p = 0.0048 at lag 9). Also a clear pass for Total CPI inflation, y/y %; CPI-trim, y/y %; Monthly real GDP by industry, y/y %; Unemployment rate (SA).

|  |  |
|---|---|
| Enter the model as | `level` — level |
| Why | already stationary in levels |
| Series read as | percent (forced by --units percent) |
| Order of integration | I(0) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | quarterly |
| History | 36.0 years (1990-01-01 → 2026-01-01, n=145) |

**Strengths**

- beats the AR benchmark for Total CPI inflation, y/y % at h=[6]
- leads CPI-trim, y/y % by 1 periods (|ρ|=0.31)
- beats the AR benchmark for Monthly real GDP by industry, y/y % at h=[3]
- beats the AR benchmark for Unemployment rate (SA) at h=[3, 6, 12]
- leads Target for the overnight rate by 3 periods (|ρ|=0.46)
- beats the AR benchmark for Target for the overnight rate at h=[3]

**Red flags**

- structural break at 2008-09 financial crisis, COVID-19 shock — expect a Q&A question on this

### How this verdict was reached

A variable passes for a target when ANY of the three tests below holds. Passing at least one target gives KEEP, passing none gives WEAK, and a correlation above 0.9 with something already on the shortlist downgrades KEEP to KEEP ONE.

| Test | Passes when | Threshold set in |
|---|---|---|
| Leads the target | peak \|correlation\| >= 0.3 at a positive lead | config.LEAD_CORR |
| Beats the AR benchmark | out-of-sample RMSE ratio < 1.0 at one or more horizons | relationships.oos_gain (fixed at 1.0) |
| Granger causality | lowest p-value across the tested lags < 0.05 | relationships.granger (fixed at 0.05) |

| Target | Leads | Beats AR benchmark | Granger | Result |
|---|---|---|---|---|
| Total CPI inflation, y/y % | no — ρ=0.50 at lead 0 | yes — best ratio 0.873 (h=[6]) | yes — p=0.0064 at lag 9 | **PASS** |
| CPI-trim, y/y % | yes — ρ=0.31 at lead 1 | no — best ratio 1.014 | yes — p=0.0000 at lag 10 | **PASS** |
| Monthly real GDP by industry, y/y % | no — ρ=0.69 at lead 0 | yes — best ratio 0.944 (h=[3]) | yes — p=0.0000 at lag 4 | **PASS** |
| Unemployment rate (SA) | no — ρ=-0.60 at lead 0 | yes — best ratio 0.827 (h=[3, 6, 12]) | yes — p=0.0133 at lag 2 | **PASS** |
| Target for the overnight rate | yes — ρ=0.46 at lead 3 | yes — best ratio 0.983 (h=[3]) | yes — p=0.0048 at lag 9 | **PASS** |

Passed 5 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** The Bank's statistical output-gap estimate: a multivariate filter that uses inflation, unemployment and capacity-use relationships to separate trend from cycle. Quarterly from 1981, latest vintage.

**Channel.** Same excess-demand channel. Being a two-sided filter it is revised most at the end of the sample, which is exactly where a forecast needs it.

**Typical lead.** 2 to 6 quarters to core inflation.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected +, observed -: contradicts)

- A rise in the variable is followed by a lower target 6 quarters later (HAC t = -3.85, p = 0.000). **Counter-intuitive:** theory expects a positive sign (excess demand lets firms raise prices). The usual explanation: headline follows energy prices more than domestic slack. Expect a Q&A question on this.
- The correlation peaks in the same period (ρ = 0.50): the variable moves with the target, which helps nowcast it more than forecast it.
- The 5-year rolling correlation moves between 0.038 and 0.883 (latest 0.855) without changing sign: the direction is stable, the strength is not.

**CPI-trim, y/y %** (expected +, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.081 at h=6), so the data say nothing reliable about direction. Theory expects a positive sign: core inflation responds to domestic excess demand.
- The correlation peaks with the variable 1 quarter ahead (ρ = 0.31), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.256 and 0.925 (latest 0.91) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected ?, observed -: ambiguous)

- A rise in the variable is followed by a lower target 3 quarters later (HAC t = -3.70, p = 0.000). Theory is ambiguous here: momentum (positive) against mean reversion of the gap (negative). The data side with the negative channel over this sample.
- The correlation peaks in the same period (ρ = 0.69): the variable moves with the target, which helps nowcast it more than forecast it.
- The 5-year rolling correlation swings between -0.315 and 0.965 (latest 0.108) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected -, observed +: contradicts)

- A rise in the variable is followed by a higher target 6 quarters later (HAC t = 4.70, p = 0.000). **Counter-intuitive:** theory expects a negative sign (excess demand draws down unemployment (Okun's law)). Check for a common driver or the policy reaction function before relying on it. Expect a Q&A question on this.
- The correlation peaks in the same period (ρ = -0.60): the variable moves with the target, which helps nowcast it more than forecast it.
- The 5-year rolling correlation swings between -0.991 and 0.286 (latest -0.871) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed -: contradicts)

- A rise in the variable is followed by a lower target 12 quarters later (HAC t = -2.77, p = 0.005). **Counter-intuitive:** theory expects a positive sign (the Bank raises the policy rate when the economy runs above capacity). Check for a common driver or the policy reaction function before relying on it. Expect a Q&A question on this.
- The correlation peaks with the variable 3 quarters ahead (ρ = 0.46), so it moves early enough to help a forecast.
- The 5-year rolling correlation moves between 0.07 and 0.888 (latest 0.07) without changing sign: the direction is stable, the strength is not.

### What the diagnostics mean

- In the form it enters the model (level), a shock fades by half in 1.9 quarters. Shocks are moderately persistent and play out within about a year.
- Its dynamics shift at 2008-09 financial crisis, COVID-19 shock (Chow test, 5%). Evidence from before the break may not describe today's economy, so lean on the post-break sample when defending the relationship.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 145 |
| Span | 1990-01-01 → 2026-01-01 |
| Frequency | quarterly (median gap 91.5 days) |
| Missing periods | 0 |
| Gaps | 0 |
| Duplicate dates | 0 |
| Longest flat run | 1 |
| Last observation | 2026-01-01 (3.0 periods ago) |
| Publication lag | — |

## 2. Transform choice

Transforms defined for this series: `level`, `diff`, `pct`, `yoy`, `diff2`.

Analysis below uses **`level`** (level).

## 3. Stationarity and order of integration

**I(0)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.000 |
| Trend strength | 0.555 |
| Seasonal dummy F-test p | 0.1304 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.689 |
| Shock half-life | 1.9 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0000 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 145 | -0.163 | 1.692 | -12.300 | -0.100 | 3.100 | -2.64 |
| pre-2020 | 120 | -0.015 | 1.255 | -3.500 | 0.000 | 3.100 | -0.22 |
| 2020-2021 | 8 | -3.013 | 4.102 | -12.300 | -1.750 | 0.900 | -1.58 |
| post-2022 | 17 | 0.135 | 1.545 | -2.300 | -0.300 | 2.400 | 0.09 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

1 observations (0.69%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 2020-04-01 | -12.300 | -8.23 |

CUSUM test on recursive residuals: p = 0.8613 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 3.37 | 0.0373 | yes |
| COVID-19 shock | 4.39 | 0.0141 | yes |
| 2022 tightening cycle | 1.31 | 0.2739 | no |

**structural break indicated at: 2008-09 financial crisis, COVID-19 shock**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | 0 | 0.504 | 0.504 | 0.0064 | 0.8731 @ h=6 |
| CPI-trim, y/y % | 1 | 0.309 | 0.286 | 0.0000 | 1.0142 @ h=6 |
| Monthly real GDP by industry, y/y % | 0 | 0.688 | 0.688 | 0.0000 | 0.9443 @ h=3 |
| Unemployment rate (SA) | 0 | -0.597 | -0.597 | 0.0133 | 0.8272 @ h=12 |
| Target for the overnight rate | 3 | 0.459 | 0.301 | 0.0048 | 0.9828 @ h=3 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.50 (moves contemporaneously with periods); Granger-causes at lag 9 (p=0.0064); beats the AR benchmark out-of-sample at h=[6]; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at quarterly frequency · 125 overlapping observations (1995-01-01 → 2026-01-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.727 | 0.727 | 0.000 | 0.09 | 1.056 |
| 3 | 0.204 | 0.238 | 0.033 | -1.57 | 1.010 |
| 6 | 0.004 | 0.223 | 0.219 | -3.85 | 0.873 |
| 12 | 0.003 | 0.004 | 0.001 | 0.20 | 1.052 |

Rolling 5-year correlation ranges 0.038 to 0.883 (latest 0.855) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.31 (leads by 1 periods); Granger-causes at lag 10 (p=0.0); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet CPI_TRIM · aligned at quarterly frequency · 125 overlapping observations (1995-01-01 → 2026-01-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.913 | 0.914 | 0.001 | 1.21 | 1.058 |
| 3 | 0.554 | 0.554 | 0.001 | -0.23 | 1.068 |
| 6 | 0.214 | 0.304 | 0.090 | -1.75 | 1.014 |
| 12 | 0.045 | 0.064 | 0.019 | -1.21 | 1.041 |

Rolling 5-year correlation ranges -0.256 to 0.925 (latest 0.91) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.69 (moves contemporaneously with periods); Granger-causes at lag 4 (p=0.0); beats the AR benchmark out-of-sample at h=[3]; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at quarterly frequency · 113 overlapping observations (1998-01-01 → 2026-01-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.429 | 0.439 | 0.011 | -1.07 | 1.034 |
| 3 | 0.020 | 0.214 | 0.194 | -3.70 | 0.944 |
| 6 | 0.021 | 0.133 | 0.113 | -2.63 | 1.022 |
| 12 | 0.001 | 0.012 | 0.011 | 0.95 | 1.006 |

Rolling 5-year correlation ranges -0.315 to 0.965 (latest 0.108) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.60 (moves contemporaneously with periods); Granger-causes at lag 2 (p=0.0133); beats the AR benchmark out-of-sample at h=[3, 6, 12]; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at quarterly frequency · 145 overlapping observations (1990-01-01 → 2026-01-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.815 | 0.820 | 0.005 | 1.28 | 1.040 |
| 3 | 0.568 | 0.618 | 0.051 | 3.58 | 0.936 |
| 6 | 0.296 | 0.454 | 0.158 | 4.70 | 0.851 |
| 12 | 0.150 | 0.368 | 0.218 | 4.39 | 0.827 |

Rolling 5-year correlation ranges -0.991 to 0.286 (latest -0.871) — unstable.


### Target for the overnight rate

peak |ρ| = 0.46 (leads by 3 periods); Granger-causes at lag 9 (p=0.0048); beats the AR benchmark out-of-sample at h=[3]; relationship unstable over time

Source: Valet V39079 · aligned at quarterly frequency · 68 overlapping observations (2009-04-01 → 2026-01-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.935 | 0.942 | 0.007 | 1.60 | 1.020 |
| 3 | 0.616 | 0.659 | 0.044 | 1.32 | 0.983 |
| 6 | 0.158 | 0.209 | 0.051 | 1.07 | 1.016 |
| 12 | 0.000 | 0.119 | 0.119 | -2.77 | — |

Rolling 5-year correlation ranges 0.07 to 0.888 (latest 0.07) — unstable.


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
