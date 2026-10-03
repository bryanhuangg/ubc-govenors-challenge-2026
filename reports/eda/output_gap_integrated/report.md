# EDA — OUTPUT_GAP_INTEGRATED

*Generated 2026-10-03T10:17:23 · Bank of Canada Valet · INDINF_OUTGAPI_Q*

> Output gap (Integrated framework) (%)

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Target for the overnight rate, Total CPI inflation, y/y %, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 5 clear passes (Total CPI inflation, y/y %; CPI-trim, y/y %; Monthly real GDP by industry, y/y %; Unemployment rate (SA); Target for the overnight rate).

*Why:* Passes for 5 of 5 target(s). Strongest evidence is for Total CPI inflation, y/y %: it leads it by 8 quarters with |ρ| = 0.52, above the 0.3 floor; it beats the AR benchmark out of sample at h=[6] (best RMSE ratio 0.883, a 11.7% gain); it Granger-causes it (p = 0.0082 at lag 9). Also a clear pass for CPI-trim, y/y %; Monthly real GDP by industry, y/y %; Unemployment rate (SA); Target for the overnight rate.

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

- leads Total CPI inflation, y/y % by 8 periods (|ρ|=0.52)
- beats the AR benchmark for Total CPI inflation, y/y % at h=[6]
- leads CPI-trim, y/y % by 8 periods (|ρ|=0.38)
- beats the AR benchmark for Monthly real GDP by industry, y/y % at h=[3]
- beats the AR benchmark for Unemployment rate (SA) at h=[3, 6, 12]
- leads Target for the overnight rate by 12 periods (|ρ|=0.47)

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
| Total CPI inflation, y/y % | yes — ρ=-0.52 at lead 8 | yes — best ratio 0.883 (h=[6]) | yes — p=0.0082 at lag 9 | **PASS** |
| CPI-trim, y/y % | yes — ρ=-0.38 at lead 8 | no — best ratio 1.015 | yes — p=0.0001 at lag 9 | **PASS** |
| Monthly real GDP by industry, y/y % | no — ρ=0.65 at lead 0 | yes — best ratio 0.970 (h=[3]) | yes — p=0.0000 at lag 4 | **PASS** |
| Unemployment rate (SA) | no — ρ=-0.61 at lead 0 | yes — best ratio 0.887 (h=[3, 6, 12]) | yes — p=0.0386 at lag 2 | **PASS** |
| Target for the overnight rate | yes — ρ=-0.47 at lead 12 | no — best ratio 1.028 | yes — p=0.0019 at lag 9 | **PASS** |

Passed 5 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** The Bank's structural output-gap estimate: potential built up from trend labour input and trend productivity. Quarterly from 1981, latest vintage.

**Channel.** Same excess-demand channel as the MPR gap. Because potential is built from its components it is less sensitive to end-of-sample filtering, so it may move more smoothly and lead core inflation more cleanly.

**Typical lead.** 2 to 6 quarters to core inflation.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected +, observed -: contradicts)

- A rise in the variable is followed by a lower target 6 quarters later (HAC t = -2.99, p = 0.003). **Counter-intuitive:** theory expects a positive sign (excess demand lets firms raise prices). The usual explanation: headline follows energy prices more than domestic slack. Expect a Q&A question on this.
- The correlation peaks with the variable 8 quarters ahead (ρ = -0.52), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.008 and 0.847 (latest 0.703) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected +, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.061 at h=12), so the data say nothing reliable about direction. Theory expects a positive sign: core inflation responds to domestic excess demand.
- The correlation peaks with the variable 8 quarters ahead (ρ = -0.38), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.535 and 0.855 (latest 0.833) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected ?, observed -: ambiguous)

- A rise in the variable is followed by a lower target 3 quarters later (HAC t = -3.69, p = 0.000). Theory is ambiguous here: momentum (positive) against mean reversion of the gap (negative). The data side with the negative channel over this sample.
- The correlation peaks in the same period (ρ = 0.65): the variable moves with the target, which helps nowcast it more than forecast it.
- The 5-year rolling correlation swings between -0.204 and 0.976 (latest -0.204) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected -, observed +: contradicts)

- A rise in the variable is followed by a higher target 12 quarters later (HAC t = 3.28, p = 0.001). **Counter-intuitive:** theory expects a negative sign (excess demand draws down unemployment (Okun's law)). Check for a common driver or the policy reaction function before relying on it. Expect a Q&A question on this.
- The correlation peaks in the same period (ρ = -0.61): the variable moves with the target, which helps nowcast it more than forecast it.
- The 5-year rolling correlation swings between -0.99 and 0.332 (latest -0.907) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed -: contradicts)

- A rise in the variable is followed by a lower target 12 quarters later (HAC t = -5.69, p = 0.000). **Counter-intuitive:** theory expects a positive sign (the Bank raises the policy rate when the economy runs above capacity). Check for a common driver or the policy reaction function before relying on it. Expect a Q&A question on this.
- The correlation peaks with the variable 12 quarters ahead (ρ = -0.47), so it moves early enough to help a forecast.
- The 5-year rolling correlation moves between 0.212 and 0.904 (latest 0.212) without changing sign: the direction is stable, the strength is not.

### What the diagnostics mean

- In the form it enters the model (level), a shock fades by half in 2.6 quarters. Shocks are moderately persistent and play out within about a year.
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
| Longest flat run | 2 |
| Last observation | 2026-01-01 (3.0 periods ago) |
| Publication lag | — |

## 2. Transform choice

Transforms defined for this series: `level`, `diff`, `pct`, `yoy`, `diff2`.

Analysis below uses **`level`** (level).

## 3. Stationarity and order of integration

**I(0)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.0003 | yes | 0.1000 | stationary (both tests agree) |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.000 |
| Trend strength | 0.658 |
| Seasonal dummy F-test p | 0.1268 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.763 |
| Shock half-life | 2.6 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0000 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 145 | -0.070 | 1.934 | -13.000 | 0.100 | 3.300 | -2.20 |
| pre-2020 | 120 | 0.166 | 1.555 | -3.400 | 0.300 | 3.300 | -0.20 |
| 2020-2021 | 8 | -3.838 | 4.056 | -13.000 | -2.700 | 0.100 | -1.57 |
| post-2022 | 17 | 0.041 | 0.982 | -1.400 | -0.300 | 1.700 | 0.39 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

1 observations (0.69%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 2020-04-01 | -13.000 | -8.03 |

CUSUM test on recursive residuals: p = 0.6365 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 6.42 | 0.0021 | yes |
| COVID-19 shock | 6.56 | 0.0019 | yes |
| 2022 tightening cycle | 0.17 | 0.8422 | no |

**structural break indicated at: 2008-09 financial crisis, COVID-19 shock**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | 8 | -0.521 | 0.413 | 0.0082 | 0.8828 @ h=6 |
| CPI-trim, y/y % | 8 | -0.377 | 0.173 | 0.0001 | 1.0152 @ h=12 |
| Monthly real GDP by industry, y/y % | 0 | 0.645 | 0.645 | 0.0000 | 0.9696 @ h=3 |
| Unemployment rate (SA) | 0 | -0.608 | -0.608 | 0.0386 | 0.8874 @ h=12 |
| Target for the overnight rate | 12 | -0.474 | 0.316 | 0.0019 | 1.028 @ h=3 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.52 (leads by 8 periods); Granger-causes at lag 9 (p=0.0082); beats the AR benchmark out-of-sample at h=[6]; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at quarterly frequency · 125 overlapping observations (1995-01-01 → 2026-01-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.727 | 0.727 | 0.000 | -0.17 | 1.067 |
| 3 | 0.204 | 0.242 | 0.037 | -1.38 | 1.039 |
| 6 | 0.004 | 0.230 | 0.225 | -2.99 | 0.883 |
| 12 | 0.003 | 0.016 | 0.013 | -1.47 | 1.003 |

Rolling 5-year correlation ranges -0.008 to 0.847 (latest 0.703) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.38 (leads by 8 periods); Granger-causes at lag 9 (p=0.0001); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet CPI_TRIM · aligned at quarterly frequency · 125 overlapping observations (1995-01-01 → 2026-01-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.913 | 0.913 | 0.000 | 0.66 | 1.054 |
| 3 | 0.554 | 0.557 | 0.003 | -0.50 | 1.073 |
| 6 | 0.214 | 0.318 | 0.103 | -1.54 | 1.018 |
| 12 | 0.045 | 0.093 | 0.048 | -1.87 | 1.015 |

Rolling 5-year correlation ranges -0.535 to 0.855 (latest 0.833) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.65 (moves contemporaneously with periods); Granger-causes at lag 4 (p=0.0); beats the AR benchmark out-of-sample at h=[3]; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at quarterly frequency · 113 overlapping observations (1998-01-01 → 2026-01-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.429 | 0.434 | 0.005 | -0.82 | 1.050 |
| 3 | 0.020 | 0.139 | 0.119 | -3.69 | 0.970 |
| 6 | 0.021 | 0.098 | 0.078 | -2.69 | 1.016 |
| 12 | 0.001 | 0.002 | 0.001 | 0.26 | 1.021 |

Rolling 5-year correlation ranges -0.204 to 0.976 (latest -0.204) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.61 (moves contemporaneously with periods); Granger-causes at lag 2 (p=0.0386); beats the AR benchmark out-of-sample at h=[3, 6, 12]; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at quarterly frequency · 145 overlapping observations (1990-01-01 → 2026-01-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.815 | 0.818 | 0.003 | 0.82 | 1.053 |
| 3 | 0.568 | 0.595 | 0.027 | 2.12 | 0.986 |
| 6 | 0.296 | 0.387 | 0.091 | 2.40 | 0.939 |
| 12 | 0.150 | 0.314 | 0.164 | 3.28 | 0.887 |

Rolling 5-year correlation ranges -0.99 to 0.332 (latest -0.907) — unstable.


### Target for the overnight rate

peak |ρ| = 0.47 (leads by 12 periods); Granger-causes at lag 9 (p=0.0019); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet V39079 · aligned at quarterly frequency · 68 overlapping observations (2009-04-01 → 2026-01-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.935 | 0.940 | 0.005 | 1.57 | 1.110 |
| 3 | 0.616 | 0.645 | 0.030 | 1.36 | 1.028 |
| 6 | 0.158 | 0.179 | 0.021 | 1.00 | 1.035 |
| 12 | 0.000 | 0.246 | 0.246 | -5.69 | — |

Rolling 5-year correlation ranges 0.212 to 0.904 (latest 0.212) — unstable.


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
