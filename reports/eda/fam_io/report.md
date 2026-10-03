# EDA — FAM_IO

*Generated 2026-10-03T10:17:39 · Bank of Canada Valet · INDINF_FAM_WIOD_Q*

> Foreign demand for Canadian non-commodity exports (FAM-IO) (2007=100)

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Target for the overnight rate, Total CPI inflation, y/y %, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 3 clear passes (Total CPI inflation, y/y %; CPI-trim, y/y %; Target for the overnight rate), 2 marginal passes (Monthly real GDP by industry, y/y %; Unemployment rate (SA)).

*Why:* Passes for 5 of 5 target(s). Strongest evidence is for Target for the overnight rate: it leads it by 6 quarters with |ρ| = 0.36, above the 0.3 floor; it beats the AR benchmark out of sample at h=[3, 6] (best RMSE ratio 0.967, a 3.3% gain); it Granger-causes it (p = 0.0406 at lag 11). Also a clear pass for Total CPI inflation, y/y %; CPI-trim, y/y %. Marginal for Monthly real GDP by industry, y/y %: the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate. Marginal for Unemployment rate (SA): the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate.

|  |  |
|---|---|
| Enter the model as | `yoy` — % change, year over year |
| Why | I(1) in levels; y/y is stationary and is the presentation convention |
| Series read as | index or price level (forced by --units index) |
| Order of integration | I(1) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | quarterly |
| History | 34.0 years (1992-01-01 → 2026-01-01, n=137) |

**Strengths**

- leads Total CPI inflation, y/y % by 1 periods (|ρ|=0.36)
- beats the AR benchmark for Total CPI inflation, y/y % at h=[1]
- beats the AR benchmark for CPI-trim, y/y % at h=[1, 3]
- beats the AR benchmark for Monthly real GDP by industry, y/y % at h=[1, 3]
- beats the AR benchmark for Unemployment rate (SA) at h=[12]
- leads Target for the overnight rate by 6 periods (|ρ|=0.36)
- beats the AR benchmark for Target for the overnight rate at h=[3, 6]

**Red flags**

- 6.0% of observations are outliers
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
| Total CPI inflation, y/y % | yes — ρ=0.36 at lead 1 | yes — best ratio 0.997 (h=[1]) | yes — p=0.0240 at lag 1 | **PASS** |
| CPI-trim, y/y % | no — ρ=-0.23 at lead -4 | yes — best ratio 0.951 (h=[1, 3]) | yes — p=0.0003 at lag 1 | **PASS** |
| Monthly real GDP by industry, y/y % | no — ρ=0.88 at lead 0 | yes — best ratio 0.992 (h=[1, 3]) | yes — p=0.0469 at lag 7 | PASS (marginal) |
| Unemployment rate (SA) | no — ρ=0.53 at lead -4 | yes — best ratio 0.989 (h=[12]) | yes — p=0.0072 at lag 7 | PASS (marginal) |
| Target for the overnight rate | yes — ρ=0.36 at lead 6 | yes — best ratio 0.967 (h=[3, 6]) | yes — p=0.0406 at lag 11 | **PASS** |

Passed 5 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** The Bank's index of foreign demand for Canadian non-commodity exports, weighting trading partners' demand components by the 2014 World Input-Output tables. 2007 = 100, quarterly from 1992.

**Channel.** Foreign demand drives Canadian non-commodity exports, and through them manufacturing output, investment and employment. It is the external-demand half of the small-open-economy block that the baseline model lacks.

**Typical lead.** Exports respond within 1 to 2 quarters; the effect on domestic prices takes a year or more.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected +, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.065 at h=1), so the data say nothing reliable about direction. Theory expects a positive sign: stronger foreign demand lifts Canadian activity and, with it, pricing power.
- The correlation peaks with the variable 1 quarter ahead (ρ = 0.36), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.77 and 0.871 (latest 0.098) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 1 quarter later (HAC t = 2.91, p = 0.004), which is the sign theory expects: export demand tightens domestic capacity, which feeds core inflation with a lag.
- The correlation peaks with the target 4 quarters ahead (ρ = -0.23): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.806 and 0.634 (latest -0.123) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected +, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.136 at h=1), so the data say nothing reliable about direction. Theory expects a positive sign: exports are a fifth of output and follow foreign demand directly.
- The correlation peaks in the same period (ρ = 0.88): the variable moves with the target, which helps nowcast it more than forecast it.
- The 5-year rolling correlation swings between -0.091 and 0.989 (latest 0.908) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected -, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.154 at h=12), so the data say nothing reliable about direction. Theory expects a negative sign: export-sector hiring follows foreign orders.
- The correlation peaks with the target 4 quarters ahead (ρ = 0.53): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.952 and 0.524 (latest 0.515) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.059 at h=6), so the data say nothing reliable about direction. Theory expects a positive sign: stronger external demand closes the output gap and brings tightening.
- The correlation peaks with the variable 6 quarters ahead (ρ = 0.36), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.593 and 0.809 (latest -0.593) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (% change, year over year), a shock fades by half in 2.6 quarters. Shocks are moderately persistent and play out within about a year.
- Its dynamics shift at COVID-19 shock (Chow test, 5%). Evidence from before the break may not describe today's economy, so lean on the post-break sample when defending the relationship.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 137 |
| Span | 1992-01-01 → 2026-01-01 |
| Frequency | quarterly (median gap 91.5 days) |
| Missing periods | 0 |
| Gaps | 0 |
| Duplicate dates | 0 |
| Longest flat run | 1 |
| Last observation | 2026-01-01 (3.0 periods ago) |
| Publication lag | — |

## 2. Transform choice

Transforms defined for this series: `level`, `log`, `diff`, `log_diff`, `pct`, `saar`, `yoy`, `diff2`.

Analysis below uses **`yoy`** (% change, year over year).

## 3. Stationarity and order of integration

**I(1)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.9946 | no | 0.0100 | non-stationary (both tests agree) |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.0993 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.000 |
| Trend strength | 0.999 |
| Seasonal dummy F-test p | 0.4485 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.767 |
| Shock half-life | 2.6 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0000 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 137 | 102.011 | 30.256 | 53.600 | 99.500 | 162.000 | 0.22 |
| pre-2020 | 112 | 91.952 | 23.212 | 53.600 | 93.900 | 135.500 | 0.08 |
| 2020-2021 | 8 | 134.925 | 6.346 | 122.400 | 135.300 | 142.200 | -0.81 |
| post-2022 | 17 | 152.794 | 5.938 | 143.300 | 152.800 | 162.000 | -0.05 |

### `yoy`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 133 | 3.337 | 2.551 | -8.657 | 3.686 | 13.971 | -1.45 |
| pre-2020 | 108 | 3.427 | 2.183 | -6.268 | 3.992 | 6.443 | -2.25 |
| 2020-2021 | 8 | 2.181 | 6.900 | -8.657 | 1.506 | 13.971 | 0.17 |
| post-2022 | 17 | 3.308 | 0.518 | 2.831 | 3.104 | 4.982 | 2.06 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

8 observations (6.02%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 2020-04-01 | -8.657 | -8.92 |
| 2021-04-01 | 13.971 | 7.43 |
| 2009-04-01 | -6.268 | -7.19 |
| 2009-01-01 | -5.408 | -6.57 |
| 2009-07-01 | -4.837 | -6.16 |
| 2020-07-01 | -2.811 | -4.69 |
| 2008-10-01 | -2.367 | -4.37 |
| 2009-10-01 | -1.919 | -4.05 |

CUSUM test on recursive residuals: p = 0.7635 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 1.77 | 0.1746 | no |
| COVID-19 shock | 6.03 | 0.0032 | yes |
| 2022 tightening cycle | 0.25 | 0.7801 | no |

**structural break indicated at: COVID-19 shock**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | 1 | 0.363 | 0.307 | 0.0240 | 0.9965 @ h=1 |
| CPI-trim, y/y % | -4 | -0.230 | -0.015 | 0.0003 | 0.9512 @ h=1 |
| Monthly real GDP by industry, y/y % | 0 | 0.878 | 0.878 | 0.0469 | 0.9917 @ h=1 |
| Unemployment rate (SA) | -4 | 0.528 | -0.164 | 0.0072 | 0.9889 @ h=12 |
| Target for the overnight rate | 6 | 0.361 | 0.117 | 0.0406 | 0.9666 @ h=6 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.36 (leads by 1 periods); Granger-causes at lag 1 (p=0.024); beats the AR benchmark out-of-sample at h=[1]; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at quarterly frequency · 125 overlapping observations (1995-01-01 → 2026-01-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.727 | 0.738 | 0.011 | 1.85 | 0.997 |
| 3 | 0.204 | 0.223 | 0.019 | 1.08 | 1.008 |
| 6 | 0.004 | 0.025 | 0.021 | -0.98 | 1.010 |
| 12 | 0.003 | 0.016 | 0.013 | -1.10 | 1.001 |

Rolling 5-year correlation ranges -0.77 to 0.871 (latest 0.098) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.23 (lags by 4 periods); Granger-causes at lag 1 (p=0.0003); beats the AR benchmark out-of-sample at h=[1, 3]; relationship unstable over time

Source: Valet CPI_TRIM · aligned at quarterly frequency · 125 overlapping observations (1995-01-01 → 2026-01-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.913 | 0.922 | 0.009 | 2.91 | 0.951 |
| 3 | 0.554 | 0.590 | 0.036 | 1.54 | 0.973 |
| 6 | 0.214 | 0.216 | 0.002 | 0.24 | 1.038 |
| 12 | 0.045 | 0.055 | 0.010 | -0.67 | 1.006 |

Rolling 5-year correlation ranges -0.806 to 0.634 (latest -0.123) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.88 (moves contemporaneously with periods); Granger-causes at lag 7 (p=0.0469); beats the AR benchmark out-of-sample at h=[1, 3]; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at quarterly frequency · 113 overlapping observations (1998-01-01 → 2026-01-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.429 | 0.441 | 0.012 | 1.49 | 0.992 |
| 3 | 0.020 | 0.031 | 0.011 | 1.02 | 0.999 |
| 6 | 0.021 | 0.021 | 0.001 | -0.28 | 1.001 |
| 12 | 0.001 | 0.005 | 0.004 | -0.53 | 1.030 |

Rolling 5-year correlation ranges -0.091 to 0.989 (latest 0.908) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.53 (lags by 4 periods); Granger-causes at lag 7 (p=0.0072); beats the AR benchmark out-of-sample at h=[12]; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at quarterly frequency · 133 overlapping observations (1993-01-01 → 2026-01-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.770 | 0.773 | 0.002 | -0.68 | 1.037 |
| 3 | 0.480 | 0.487 | 0.007 | -0.84 | 1.024 |
| 6 | 0.162 | 0.163 | 0.000 | -0.06 | 1.023 |
| 12 | 0.067 | 0.102 | 0.035 | 1.43 | 0.989 |

Rolling 5-year correlation ranges -0.952 to 0.524 (latest 0.515) — unstable.


### Target for the overnight rate

peak |ρ| = 0.36 (leads by 6 periods); Granger-causes at lag 11 (p=0.0406); beats the AR benchmark out-of-sample at h=[3, 6]; relationship unstable over time

Source: Valet V39079 · aligned at quarterly frequency · 68 overlapping observations (2009-04-01 → 2026-01-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.935 | 0.936 | 0.001 | 1.74 | 1.005 |
| 3 | 0.616 | 0.628 | 0.013 | 1.88 | 0.996 |
| 6 | 0.158 | 0.257 | 0.099 | 1.89 | 0.967 |
| 12 | 0.000 | 0.005 | 0.005 | -0.35 | — |

Rolling 5-year correlation ranges -0.593 to 0.809 (latest -0.593) — unstable.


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
