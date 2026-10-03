# EDA — GRACE

*Generated 2026-10-03T10:17:46 · Bank of Canada Valet · INDINF_GRACE_Q*

> Foreign demand for Canadian non-commodity exports (GRACE) (2007=100)

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Target for the overnight rate, Total CPI inflation, y/y %**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 2 clear passes (CPI-trim, y/y %; Monthly real GDP by industry, y/y %), 2 marginal passes (Total CPI inflation, y/y %; Target for the overnight rate), 1 fail (Unemployment rate (SA)).

*Why:* Passes for 4 of 5 target(s). Strongest evidence is for CPI-trim, y/y %: it beats the AR benchmark out of sample at h=[1, 3] (best RMSE ratio 0.964, a 3.6% gain); it Granger-causes it (p = 0.0007 at lag 1). Also a clear pass for Monthly real GDP by industry, y/y %. Marginal for Total CPI inflation, y/y %: the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate. Marginal for Target for the overnight rate: the pass rests only on an RMSE gain under 2%, so it would not survive a stricter gate. Fails all three tests for Unemployment rate (SA).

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

- beats the AR benchmark for Total CPI inflation, y/y % at h=[1]
- beats the AR benchmark for CPI-trim, y/y % at h=[1, 3]
- beats the AR benchmark for Monthly real GDP by industry, y/y % at h=[1, 3]
- beats the AR benchmark for Target for the overnight rate at h=[1, 3, 6]

**Red flags**

- 3.8% of observations are outliers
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
| Total CPI inflation, y/y % | no — ρ=-0.29 at lead 8 | yes — best ratio 0.999 (h=[1]) | yes — p=0.0390 at lag 1 | PASS (marginal) |
| CPI-trim, y/y % | no — ρ=-0.30 at lead -3 | yes — best ratio 0.964 (h=[1, 3]) | yes — p=0.0007 at lag 1 | **PASS** |
| Monthly real GDP by industry, y/y % | no — ρ=0.83 at lead 0 | yes — best ratio 0.972 (h=[1, 3]) | yes — p=0.0066 at lag 4 | **PASS** |
| Unemployment rate (SA) | no — ρ=0.61 at lead -4 | no — best ratio 1.003 | no — p=0.3787 at lag 12 | fail |
| Target for the overnight rate | no — ρ=-0.31 at lead -4 | yes — best ratio 0.985 (h=[1, 3, 6]) | no — p=0.1385 at lag 1 | PASS (marginal) |

Passed 4 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** The Bank's broader foreign-demand index for Canadian non-commodity exports, with time-varying weights estimated from a wide set of international indicators. 2007 = 100, quarterly from 1992.

**Channel.** As for FAM-IO: foreign demand drives non-commodity exports and the domestic activity behind them.

**Typical lead.** Exports respond within 1 to 2 quarters; domestic prices take a year or more.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected +, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.101 at h=1), so the data say nothing reliable about direction. Theory expects a positive sign: stronger foreign demand lifts Canadian activity and pricing power.
- The correlation peaks with the variable 8 quarters ahead (ρ = -0.29), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.694 and 0.822 (latest 0.22) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 1 quarter later (HAC t = 3.08, p = 0.002), which is the sign theory expects: export demand tightens domestic capacity, which feeds core inflation with a lag.
- The correlation peaks with the target 3 quarters ahead (ρ = -0.30): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.872 and 0.697 (latest 0.013) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 1 quarter later (HAC t = 2.12, p = 0.034), which is the sign theory expects: exports follow foreign demand directly.
- The correlation peaks in the same period (ρ = 0.83): the variable moves with the target, which helps nowcast it more than forecast it.
- The 5-year rolling correlation moves between 0.282 and 0.976 (latest 0.947) without changing sign: the direction is stable, the strength is not.

**Unemployment rate (SA)** (expected -, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.304 at h=3), so the data say nothing reliable about direction. Theory expects a negative sign: export-sector hiring follows foreign orders.
- The correlation peaks with the target 4 quarters ahead (ρ = 0.61): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.925 and 0.709 (latest 0.417) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.057 at h=1), so the data say nothing reliable about direction. Theory expects a positive sign: stronger external demand closes the output gap and brings tightening.
- The correlation peaks with the target 4 quarters ahead (ρ = -0.31): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.56 and 0.644 (latest -0.559) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (% change, year over year), a shock fades by half in 3 quarters. Shocks are moderately persistent and play out within about a year.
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
| `level` | 0.8280 | no | 0.0100 | non-stationary (both tests agree) |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.0466 | conflicting (ADF says stationary, KPSS disagrees) — likely trend-stationary or near-unit-root |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.000 |
| Trend strength | 0.992 |
| Seasonal dummy F-test p | 0.5497 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.793 |
| Shock half-life | 3.0 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0000 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 137 | 95.463 | 26.604 | 44.500 | 95.700 | 143.300 | -0.06 |
| pre-2020 | 112 | 87.199 | 21.647 | 44.500 | 88.300 | 124.800 | -0.25 |
| 2020-2021 | 8 | 120.888 | 8.784 | 101.200 | 123.550 | 129.100 | -1.53 |
| post-2022 | 17 | 137.941 | 3.629 | 132.000 | 138.300 | 143.300 | -0.18 |

### `yoy`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 133 | 3.636 | 5.816 | -19.552 | 3.966 | 24.308 | -1.28 |
| pre-2020 | 108 | 3.917 | 5.558 | -19.552 | 4.333 | 12.560 | -1.77 |
| 2020-2021 | 8 | 1.652 | 12.315 | -18.715 | 1.539 | 24.308 | 0.24 |
| post-2022 | 17 | 2.783 | 1.693 | 0.420 | 2.177 | 6.366 | 0.84 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

5 observations (3.76%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 2009-04-01 | -19.552 | -6.44 |
| 2020-04-01 | -18.715 | -6.21 |
| 2009-01-01 | -17.374 | -5.84 |
| 2021-04-01 | 24.308 | 5.57 |
| 2009-07-01 | -15.569 | -5.35 |

CUSUM test on recursive residuals: p = 0.6510 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 1.98 | 0.1423 | no |
| COVID-19 shock | 7.94 | 0.0006 | yes |
| 2022 tightening cycle | 0.17 | 0.8480 | no |

**structural break indicated at: COVID-19 shock**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | 8 | -0.285 | 0.221 | 0.0390 | 0.9987 @ h=1 |
| CPI-trim, y/y % | -3 | -0.304 | -0.142 | 0.0007 | 0.9639 @ h=1 |
| Monthly real GDP by industry, y/y % | 0 | 0.830 | 0.830 | 0.0066 | 0.9719 @ h=3 |
| Unemployment rate (SA) | -4 | 0.606 | 0.036 | 0.3787 | 1.0031 @ h=12 |
| Target for the overnight rate | -4 | -0.311 | 0.022 | 0.1385 | 0.9847 @ h=6 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.29 (leads by 8 periods); Granger-causes at lag 1 (p=0.039); beats the AR benchmark out-of-sample at h=[1]; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at quarterly frequency · 125 overlapping observations (1995-01-01 → 2026-01-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.727 | 0.736 | 0.009 | 1.64 | 0.999 |
| 3 | 0.204 | 0.217 | 0.012 | 0.96 | 1.013 |
| 6 | 0.004 | 0.015 | 0.011 | -0.78 | 1.016 |
| 12 | 0.003 | 0.013 | 0.009 | -0.91 | 1.009 |

Rolling 5-year correlation ranges -0.694 to 0.822 (latest 0.22) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.30 (lags by 3 periods); Granger-causes at lag 1 (p=0.0007); beats the AR benchmark out-of-sample at h=[1, 3]; relationship unstable over time

Source: Valet CPI_TRIM · aligned at quarterly frequency · 125 overlapping observations (1995-01-01 → 2026-01-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.913 | 0.921 | 0.008 | 3.08 | 0.964 |
| 3 | 0.554 | 0.584 | 0.030 | 1.69 | 0.986 |
| 6 | 0.214 | 0.219 | 0.005 | 0.45 | 1.027 |
| 12 | 0.045 | 0.048 | 0.002 | -0.34 | 1.009 |

Rolling 5-year correlation ranges -0.872 to 0.697 (latest 0.013) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.83 (moves contemporaneously with periods); Granger-causes at lag 4 (p=0.0066); beats the AR benchmark out-of-sample at h=[1, 3]; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at quarterly frequency · 113 overlapping observations (1998-01-01 → 2026-01-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.429 | 0.452 | 0.023 | 2.12 | 0.985 |
| 3 | 0.020 | 0.078 | 0.059 | 1.78 | 0.972 |
| 6 | 0.021 | 0.042 | 0.022 | 1.43 | 1.012 |
| 12 | 0.001 | 0.012 | 0.010 | -1.20 | 1.024 |

Rolling 5-year correlation ranges 0.282 to 0.976 (latest 0.947) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.61 (lags by 4 periods); no Granger causality (best p=0.3787); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at quarterly frequency · 133 overlapping observations (1993-01-01 → 2026-01-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.770 | 0.772 | 0.001 | -0.56 | 1.028 |
| 3 | 0.480 | 0.488 | 0.009 | -1.03 | 1.020 |
| 6 | 0.162 | 0.164 | 0.002 | -0.38 | 1.025 |
| 12 | 0.067 | 0.080 | 0.014 | 0.85 | 1.003 |

Rolling 5-year correlation ranges -0.925 to 0.709 (latest 0.417) — unstable.


### Target for the overnight rate

peak |ρ| = 0.31 (lags by 4 periods); no Granger causality (best p=0.1385); beats the AR benchmark out-of-sample at h=[1, 3, 6]; relationship unstable over time

Source: Valet V39079 · aligned at quarterly frequency · 68 overlapping observations (2009-04-01 → 2026-01-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.935 | 0.937 | 0.002 | 1.91 | 0.992 |
| 3 | 0.616 | 0.627 | 0.011 | 1.77 | 0.994 |
| 6 | 0.158 | 0.218 | 0.060 | 1.46 | 0.985 |
| 12 | 0.000 | 0.007 | 0.007 | -0.48 | — |

Rolling 5-year correlation ranges -0.56 to 0.644 (latest -0.559) — unstable.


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
