# EDA — US_GDP

*Generated 2026-10-03T10:22:55 · FRED · GDPC1*

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Target for the overnight rate, Total CPI inflation, y/y %**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 3 clear passes (Total CPI inflation, y/y %; CPI-trim, y/y %; Target for the overnight rate), 1 marginal pass (Monthly real GDP by industry, y/y %), 1 fail (Unemployment rate (SA)).

*Why:* Passes for 4 of 5 target(s). Strongest evidence is for Target for the overnight rate: it leads it by 6 quarters with |ρ| = 0.37, above the 0.3 floor; it beats the AR benchmark out of sample at h=[6] (best RMSE ratio 0.968, a 3.2% gain); it Granger-causes it (p = 0.0143 at lag 11). Also a clear pass for Total CPI inflation, y/y %; CPI-trim, y/y %. Marginal for Monthly real GDP by industry, y/y %: the pass rests only on an RMSE gain under 2%, so it would not survive a stricter gate. Fails all three tests for Unemployment rate (SA).

|  |  |
|---|---|
| Enter the model as | `yoy` — % change, year over year |
| Why | I(1) in levels; y/y is stationary and is the presentation convention |
| Series read as | index or price level (forced by --units level) |
| Order of integration | I(1) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | quarterly |
| History | 36.2 years (1990-01-01 → 2026-04-01, n=146) |

**Strengths**

- leads Total CPI inflation, y/y % by 2 periods (|ρ|=0.34)
- beats the AR benchmark for Total CPI inflation, y/y % at h=[1, 3]
- beats the AR benchmark for CPI-trim, y/y % at h=[1, 3]
- beats the AR benchmark for Monthly real GDP by industry, y/y % at h=[3]
- leads Target for the overnight rate by 6 periods (|ρ|=0.37)
- beats the AR benchmark for Target for the overnight rate at h=[6]

**Red flags**

- 4.2% of observations are outliers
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
| Total CPI inflation, y/y % | yes — ρ=0.34 at lead 2 | yes — best ratio 0.985 (h=[1, 3]) | yes — p=0.0102 at lag 1 | **PASS** |
| CPI-trim, y/y % | no — ρ=0.20 at lead 4 | yes — best ratio 0.956 (h=[1, 3]) | yes — p=0.0003 at lag 1 | **PASS** |
| Monthly real GDP by industry, y/y % | no — ρ=0.87 at lead 0 | yes — best ratio 0.999 (h=[3]) | no — p=0.4025 at lag 6 | PASS (marginal) |
| Unemployment rate (SA) | no — ρ=0.51 at lead -4 | no — best ratio 1.037 | no — p=0.4137 at lag 7 | fail |
| Target for the overnight rate | yes — ρ=0.37 at lead 6 | yes — best ratio 0.968 (h=[6]) | yes — p=0.0143 at lag 11 | **PASS** |

Passed 4 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** US real GDP in chained 2017 dollars, quarterly, seasonally adjusted at annual rates. Enters as year-over-year growth.

**Channel.** Three quarters of Canadian exports go to the US, so US demand drives Canadian exports, manufacturing and investment. It is also the main channel through which tariffs and US recessions reach Canada.

**Typical lead.** Exports respond within 1 to 2 quarters; Canadian prices a year or more later.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 1 quarter later (HAC t = 2.41, p = 0.016), which is the sign theory expects: US demand lifts Canadian activity and, with global growth, commodity prices.
- The correlation peaks with the variable 2 quarters ahead (ρ = 0.34), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.623 and 0.87 (latest 0.004) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 1 quarter later (HAC t = 2.71, p = 0.007), which is the sign theory expects: export demand tightens Canadian capacity, which feeds core inflation with a lag.
- The correlation peaks with the variable 4 quarters ahead (ρ = 0.20), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.868 and 0.557 (latest -0.105) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected +, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.119 at h=6), so the data say nothing reliable about direction. Theory expects a positive sign: Canadian exports and investment follow US demand closely.
- The correlation peaks in the same period (ρ = 0.87): the variable moves with the target, which helps nowcast it more than forecast it.
- The 5-year rolling correlation swings between -0.179 and 0.978 (latest 0.445) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected -, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.638 at h=3), so the data say nothing reliable about direction. Theory expects a negative sign: export-sector hiring follows US orders.
- The correlation peaks with the target 4 quarters ahead (ρ = 0.51): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.969 and 0.845 (latest 0.233) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 6 quarters later (HAC t = 2.11, p = 0.035), which is the sign theory expects: stronger US demand closes the Canadian output gap, and the Bank tends to follow the Fed's cycle.
- The correlation peaks with the variable 6 quarters ahead (ρ = 0.37), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.629 and 0.625 (latest -0.437) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (% change, year over year), a shock fades by half in 1.7 quarters. Shocks are moderately persistent and play out within about a year.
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
| Longest flat run | 0 |
| Last observation | 2026-04-01 (2.0 periods ago) |
| Publication lag | — |

## 2. Transform choice

Transforms defined for this series: `level`, `log`, `diff`, `log_diff`, `pct`, `saar`, `yoy`, `diff2`.

Analysis below uses **`yoy`** (% change, year over year).

## 3. Stationarity and order of integration

**I(1)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.9939 | no | 0.0100 | non-stationary (both tests agree) |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.000 |
| Trend strength | 0.998 |
| Seasonal dummy F-test p | 0.3547 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.663 |
| Shock half-life | 1.7 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0000 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 146 | 16,487.874 | 4,043.963 | 9,951.916 | 16,572.288 | 24,408.011 | 0.11 |
| pre-2020 | 120 | 15,188.475 | 3,159.814 | 9,951.916 | 15,757.803 | 20,985.448 | -0.11 |
| 2020-2021 | 8 | 20,920.251 | 895.770 | 19,077.992 | 20,949.268 | 22,001.640 | -0.96 |
| post-2022 | 18 | 23,180.590 | 821.366 | 21,945.682 | 23,218.024 | 24,408.011 | -0.09 |

### `yoy`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 142 | 2.528 | 2.012 | -7.399 | 2.636 | 12.559 | -0.65 |
| pre-2020 | 116 | 2.537 | 1.663 | -3.979 | 2.656 | 5.244 | -1.42 |
| 2020-2021 | 8 | 2.155 | 5.918 | -7.399 | 1.639 | 12.559 | 0.19 |
| post-2022 | 18 | 2.637 | 0.611 | 1.231 | 2.620 | 3.975 | 0.03 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

6 observations (4.23%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 2020-04-01 | -7.399 | -8.43 |
| 2021-04-01 | 12.559 | 8.33 |
| 2009-04-01 | -3.979 | -5.55 |
| 2009-01-01 | -3.234 | -4.93 |
| 2009-07-01 | -3.133 | -4.84 |
| 2008-10-01 | -2.541 | -4.35 |

CUSUM test on recursive residuals: p = 0.3721 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 2.85 | 0.0610 | no |
| COVID-19 shock | 7.35 | 0.0009 | yes |
| 2022 tightening cycle | 0.20 | 0.8209 | no |

**structural break indicated at: COVID-19 shock**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | 2 | 0.335 | 0.238 | 0.0102 | 0.9848 @ h=1 |
| CPI-trim, y/y % | 4 | 0.203 | -0.047 | 0.0003 | 0.9559 @ h=1 |
| Monthly real GDP by industry, y/y % | 0 | 0.867 | 0.867 | 0.4025 | 0.9988 @ h=3 |
| Unemployment rate (SA) | -4 | 0.508 | -0.120 | 0.4137 | 1.0369 @ h=1 |
| Target for the overnight rate | 6 | 0.366 | 0.144 | 0.0143 | 0.9681 @ h=6 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.34 (leads by 2 periods); Granger-causes at lag 1 (p=0.0102); beats the AR benchmark out-of-sample at h=[1, 3]; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at quarterly frequency · 126 overlapping observations (1995-01-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.728 | 0.742 | 0.014 | 2.41 | 0.985 |
| 3 | 0.204 | 0.247 | 0.043 | 1.50 | 0.990 |
| 6 | 0.004 | 0.006 | 0.002 | -0.28 | 1.035 |
| 12 | 0.003 | 0.004 | 0.001 | -0.34 | 1.016 |

Rolling 5-year correlation ranges -0.623 to 0.87 (latest 0.004) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.20 (leads by 4 periods); Granger-causes at lag 1 (p=0.0003); beats the AR benchmark out-of-sample at h=[1, 3]; relationship unstable over time

Source: Valet CPI_TRIM · aligned at quarterly frequency · 126 overlapping observations (1995-01-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.913 | 0.922 | 0.009 | 2.71 | 0.956 |
| 3 | 0.554 | 0.601 | 0.047 | 1.63 | 0.971 |
| 6 | 0.214 | 0.225 | 0.011 | 0.55 | 1.053 |
| 12 | 0.045 | 0.045 | 0.000 | 0.03 | 1.025 |

Rolling 5-year correlation ranges -0.868 to 0.557 (latest -0.105) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.87 (moves contemporaneously with periods); no Granger causality (best p=0.4025); beats the AR benchmark out-of-sample at h=[3]; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at quarterly frequency · 114 overlapping observations (1998-01-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.429 | 0.431 | 0.002 | 0.59 | 1.006 |
| 3 | 0.020 | 0.051 | 0.031 | 1.35 | 0.999 |
| 6 | 0.021 | 0.050 | 0.030 | 1.56 | 1.002 |
| 12 | 0.001 | 0.002 | 0.000 | 0.14 | 1.015 |

Rolling 5-year correlation ranges -0.179 to 0.978 (latest 0.445) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.51 (lags by 4 periods); no Granger causality (best p=0.4137); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at quarterly frequency · 142 overlapping observations (1991-01-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.819 | 0.819 | 0.000 | -0.27 | 1.037 |
| 3 | 0.587 | 0.590 | 0.003 | -0.47 | 1.043 |
| 6 | 0.311 | 0.314 | 0.003 | -0.38 | 1.082 |
| 12 | 0.173 | 0.175 | 0.003 | 0.38 | 1.064 |

Rolling 5-year correlation ranges -0.969 to 0.845 (latest 0.233) — unstable.


### Target for the overnight rate

peak |ρ| = 0.37 (leads by 6 periods); Granger-causes at lag 11 (p=0.0143); beats the AR benchmark out-of-sample at h=[6]; relationship unstable over time

Source: Valet V39079 · aligned at quarterly frequency · 69 overlapping observations (2009-04-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.935 | 0.936 | 0.000 | 0.82 | 1.011 |
| 3 | 0.616 | 0.622 | 0.006 | 1.32 | 1.005 |
| 6 | 0.158 | 0.255 | 0.097 | 2.11 | 0.968 |
| 12 | 0.000 | 0.001 | 0.001 | 0.14 | — |

Rolling 5-year correlation ranges -0.629 to 0.625 (latest -0.437) — unstable.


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
