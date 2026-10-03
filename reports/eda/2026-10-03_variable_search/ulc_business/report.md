# EDA — ULC_BUSINESS

*Generated 2026-10-03T10:24:09 · Statistics Canada · v1409159 (table 36100206)*

> Canada;Business sector;Unit labour cost

## Verdict

**KEEP — informative for: Monthly real GDP by industry, y/y %, Target for the overnight rate, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 3 marginal passes (Monthly real GDP by industry, y/y %; Unemployment rate (SA); Target for the overnight rate), 2 fails (Total CPI inflation, y/y %; CPI-trim, y/y %). Every pass is marginal, so this is the weakest kind of KEEP.

*Why:* Passes for 3 of 5 target(s). Marginal for Monthly real GDP by industry, y/y %: the pass rests only on Granger, so it would not survive a stricter gate. Marginal for Unemployment rate (SA): the pass rests only on Granger, so it would not survive a stricter gate. Marginal for Target for the overnight rate: the pass rests only on an RMSE gain under 2%, so it would not survive a stricter gate. Fails all three tests for Total CPI inflation, y/y %; CPI-trim, y/y %. Every pass is marginal, so treat this KEEP as provisional.

|  |  |
|---|---|
| Enter the model as | `diff2` — second difference |
| Why | level and first difference both look non-stationary |
| Series read as | index or price level (forced by --units index) |
| Order of integration | I(2) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | quarterly |
| History | 36.2 years (1990-01-01 → 2026-04-01, n=146) |

**Strengths**

- beats the AR benchmark for Target for the overnight rate at h=[1]

**Red flags**

- publication lag of 155 days limits nowcasting use

### How this verdict was reached

A variable passes for a target when ANY of the three tests below holds. Passing at least one target gives KEEP, passing none gives WEAK, and a correlation above 0.9 with something already on the shortlist downgrades KEEP to KEEP ONE.

| Test | Passes when | Threshold set in |
|---|---|---|
| Leads the target | peak \|correlation\| >= 0.3 at a positive lead | config.LEAD_CORR |
| Beats the AR benchmark | out-of-sample RMSE ratio < 1.0 at one or more horizons | relationships.oos_gain (fixed at 1.0) |
| Granger causality | lowest p-value across the tested lags < 0.05 | relationships.granger (fixed at 0.05) |

| Target | Leads | Beats AR benchmark | Granger | Result |
|---|---|---|---|---|
| Total CPI inflation, y/y % | no — ρ=-0.08 at lead -9 | no — best ratio 1.009 | no — p=0.2181 at lag 5 | fail |
| CPI-trim, y/y % | no — ρ=-0.05 at lead -6 | no — best ratio 1.010 | no — p=0.5070 at lag 2 | fail |
| Monthly real GDP by industry, y/y % | no — ρ=-0.21 at lead 3 | no — best ratio 1.008 | yes — p=0.0000 at lag 9 | PASS (marginal) |
| Unemployment rate (SA) | no — ρ=-0.12 at lead -1 | no — best ratio 1.009 | yes — p=0.0233 at lag 12 | PASS (marginal) |
| Target for the overnight rate | no — ρ=-0.08 at lead -2 | yes — best ratio 0.997 (h=[1]) | no — p=0.1161 at lag 5 | PASS (marginal) |

Passed 3 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** Labour compensation per unit of real output in the business sector, index, quarterly, seasonally adjusted, from 1981. Enters as year-over-year growth.

**Channel.** Unit labour costs are wages net of productivity, so they are the cost measure that actually matters for prices: firms pass on wage growth only to the extent it is not matched by output per hour.

**Typical lead.** Passes into core prices over 2 to 4 quarters.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected +, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.407 at h=12), so the data say nothing reliable about direction. Theory expects a positive sign: higher unit costs are passed on to prices.
- The correlation peaks with the target 9 quarters ahead (ρ = -0.08): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.453 and 0.244 (latest 0.034) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected +, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.674 at h=6), so the data say nothing reliable about direction. Theory expects a positive sign: unit labour costs are the main driver of service prices in core.
- The correlation peaks with the target 6 quarters ahead (ρ = -0.05): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.32 and 0.219 (latest 0.15) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected -, observed -: matches)

- A rise in the variable is followed by a lower target 3 quarters later (HAC t = -2.16, p = 0.031), which is the sign theory expects: unit costs rise when output falls faster than employment, so a rise often marks a slowdown.
- The correlation peaks with the variable 3 quarters ahead (ρ = -0.21), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.439 and 0.422 (latest -0.197) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected ?, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.243 at h=3), so the data say nothing reliable about direction.
- The correlation peaks with the target 1 quarter ahead (ρ = -0.12): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.36 and 0.449 (latest -0.138) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.117 at h=1), so the data say nothing reliable about direction. Theory expects a positive sign: the Bank watches unit labour costs as the measure of second-round pressure.
- The correlation peaks with the target 2 quarters ahead (ρ = -0.08): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.352 and 0.268 (latest 0.054) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (second difference), a shock fades by half in 1.2 quarters. Shocks are moderately persistent and play out within about a year.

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
| Publication lag | 155 days |

## 2. Transform choice

Transforms defined for this series: `level`, `log`, `diff`, `log_diff`, `pct`, `saar`, `yoy`, `diff2`.

Analysis below uses **`diff2`** (second difference).

## 3. Stationarity and order of integration

**I(2)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 1.0000 | no | 0.0100 | non-stationary (both tests agree) |
| `diff` | 0.0000 | yes | 0.0192 | conflicting (ADF says stationary, KPSS disagrees) — likely trend-stationary or near-unit-root |
| `diff2` | 0.0000 | yes | 0.0976 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.000 |
| Trend strength | 0.999 |
| Seasonal dummy F-test p | 0.2376 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | -0.558 |
| Shock half-life | 1.2 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0000 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 146 | 90.132 | 19.112 | 64.143 | 89.956 | 134.300 | 0.65 |
| pre-2020 | 120 | 83.226 | 12.593 | 64.143 | 79.297 | 106.388 | 0.27 |
| 2020-2021 | 8 | 111.018 | 2.898 | 106.558 | 110.166 | 114.896 | 0.05 |
| post-2022 | 18 | 126.890 | 5.427 | 116.469 | 128.927 | 134.300 | -0.70 |

### `diff2`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 144 | -0.001 | 1.086 | -5.261 | -0.025 | 3.571 | -0.05 |
| pre-2020 | 118 | -0.001 | 0.883 | -2.140 | -0.010 | 2.993 | 0.53 |
| 2020-2021 | 8 | -0.063 | 2.989 | -5.261 | -0.902 | 3.571 | -0.27 |
| post-2022 | 18 | 0.024 | 0.935 | -1.310 | -0.071 | 2.087 | 0.44 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

2 observations (1.39%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 2020-07-01 | -5.261 | -5.88 |
| 2020-04-01 | 3.571 | 4.04 |

CUSUM test on recursive residuals: p = 0.9999 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 0.14 | 0.8728 | no |
| COVID-19 shock | 1.59 | 0.2069 | no |
| 2022 tightening cycle | 0.14 | 0.8717 | no |

**no break detected at the tested dates**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | -9 | -0.076 | 0.021 | 0.2181 | 1.0087 @ h=12 |
| CPI-trim, y/y % | -6 | -0.051 | 0.014 | 0.5070 | 1.0099 @ h=1 |
| Monthly real GDP by industry, y/y % | 3 | -0.208 | 0.049 | 0.0000 | 1.0078 @ h=12 |
| Unemployment rate (SA) | -1 | -0.117 | 0.035 | 0.0233 | 1.0087 @ h=1 |
| Target for the overnight rate | -2 | -0.075 | -0.036 | 0.1161 | 0.9974 @ h=1 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.08 (lags by 9 periods); no Granger causality (best p=0.2181); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at quarterly frequency · 126 overlapping observations (1995-01-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.728 | 0.728 | 0.000 | 0.11 | 1.009 |
| 3 | 0.204 | 0.204 | 0.000 | -0.06 | 1.018 |
| 6 | 0.004 | 0.005 | 0.000 | 0.29 | 1.027 |
| 12 | 0.003 | 0.004 | 0.001 | -0.83 | 1.009 |

Rolling 5-year correlation ranges -0.453 to 0.244 (latest 0.034) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.05 (lags by 6 periods); no Granger causality (best p=0.507); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet CPI_TRIM · aligned at quarterly frequency · 126 overlapping observations (1995-01-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.913 | 0.913 | 0.000 | -0.17 | 1.010 |
| 3 | 0.554 | 0.554 | 0.000 | -0.31 | 1.015 |
| 6 | 0.214 | 0.215 | 0.001 | 0.42 | 1.034 |
| 12 | 0.045 | 0.045 | 0.000 | 0.17 | 1.012 |

Rolling 5-year correlation ranges -0.32 to 0.219 (latest 0.15) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.21 (leads by 3 periods); Granger-causes at lag 9 (p=0.0); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at quarterly frequency · 114 overlapping observations (1998-01-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.429 | 0.429 | 0.000 | 0.08 | 1.012 |
| 3 | 0.020 | 0.067 | 0.047 | -2.16 | 1.019 |
| 6 | 0.021 | 0.021 | 0.001 | -0.62 | 1.009 |
| 12 | 0.001 | 0.004 | 0.003 | -0.99 | 1.008 |

Rolling 5-year correlation ranges -0.439 to 0.422 (latest -0.197) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.12 (lags by 1 periods); Granger-causes at lag 12 (p=0.0233); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at quarterly frequency · 144 overlapping observations (1990-07-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.816 | 0.819 | 0.002 | -1.05 | 1.009 |
| 3 | 0.581 | 0.583 | 0.002 | -1.17 | 1.014 |
| 6 | 0.310 | 0.310 | 0.001 | -0.66 | 1.022 |
| 12 | 0.170 | 0.170 | 0.000 | -0.32 | 1.023 |

Rolling 5-year correlation ranges -0.36 to 0.449 (latest -0.138) — unstable.


### Target for the overnight rate

peak |ρ| = 0.08 (lags by 2 periods); no Granger causality (best p=0.1161); beats the AR benchmark out-of-sample at h=[1]; relationship unstable over time

Source: Valet V39079 · aligned at quarterly frequency · 69 overlapping observations (2009-04-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.935 | 0.936 | 0.001 | 1.57 | 0.997 |
| 3 | 0.616 | 0.616 | 0.000 | 0.38 | 1.005 |
| 6 | 0.158 | 0.160 | 0.002 | 0.98 | 1.008 |
| 12 | 0.000 | 0.000 | 0.000 | 0.03 | — |

Rolling 5-year correlation ranges -0.352 to 0.268 (latest 0.054) — unstable.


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
