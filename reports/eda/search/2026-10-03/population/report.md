# EDA — POPULATION

*Generated 2026-10-03T10:25:18 · Statistics Canada · v1 (table 17100009)*

> Canada

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Target for the overnight rate**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 2 marginal passes (CPI-trim, y/y %; Target for the overnight rate), 3 fails (Total CPI inflation, y/y %; Monthly real GDP by industry, y/y %; Unemployment rate (SA)). Every pass is marginal, so this is the weakest kind of KEEP.

*Why:* Passes for 2 of 5 target(s). Marginal for CPI-trim, y/y %: the pass rests only on Granger, so it would not survive a stricter gate. Marginal for Target for the overnight rate: the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate. Fails all three tests for Total CPI inflation, y/y %; Monthly real GDP by industry, y/y %; Unemployment rate (SA). Every pass is marginal, so treat this KEEP as provisional.

|  |  |
|---|---|
| Enter the model as | `diff2` — second difference |
| Why | level and first difference both look non-stationary |
| Series read as | index or price level (forced by --units level) |
| Order of integration | I(2) |
| Seasonality | moderate seasonality — check whether the source is already SA |
| Frequency | quarterly |
| History | 36.5 years (1990-01-01 → 2026-07-01, n=147) |

**Strengths**

- beats the AR benchmark for Target for the overnight rate at h=[1]

**Red flags**

- publication lag of 84 days limits nowcasting use
- 10.3% of observations are outliers

### How this verdict was reached

A variable passes for a target when ANY of the three tests below holds. Passing at least one target gives KEEP, passing none gives WEAK, and a correlation above 0.9 with something already on the shortlist downgrades KEEP to KEEP ONE.

| Test | Passes when | Threshold set in |
|---|---|---|
| Leads the target | peak \|correlation\| >= 0.3 at a positive lead | config.LEAD_CORR |
| Beats the AR benchmark | out-of-sample RMSE ratio < 1.0 at one or more horizons | relationships.oos_gain (fixed at 1.0) |
| Granger causality | lowest p-value across the tested lags < 0.05 | relationships.granger (fixed at 0.05) |

| Target | Leads | Beats AR benchmark | Granger | Result |
|---|---|---|---|---|
| Total CPI inflation, y/y % | no — ρ=-0.17 at lead -9 | no — best ratio 1.008 | no — p=0.4850 at lag 8 | fail |
| CPI-trim, y/y % | no — ρ=-0.15 at lead -9 | no — best ratio 1.007 | yes — p=0.0353 at lag 12 | PASS (marginal) |
| Monthly real GDP by industry, y/y % | no — ρ=0.15 at lead 1 | no — best ratio 1.005 | no — p=0.3775 at lag 1 | fail |
| Unemployment rate (SA) | no — ρ=0.13 at lead -9 | no — best ratio 1.004 | no — p=0.0895 at lag 1 | fail |
| Target for the overnight rate | no — ρ=-0.20 at lead -5 | yes — best ratio 0.991 (h=[1]) | yes — p=0.0363 at lag 10 | PASS (marginal) |

Passed 2 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** Canada's population estimate, quarterly from 1946. Enters as year-over-year growth.

**Channel.** Population growth, mostly immigration since 2015, drives labour supply, housing demand and aggregate consumption. It raises potential output and demand at once, so its net effect on inflation depends on which arrives first; the 2022-24 surge raised shelter inflation and unemployment together.

**Typical lead.** Slow; effects build over 1 to 2 years.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected ?, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.764 at h=6), so the data say nothing reliable about direction.
- The correlation peaks with the target 9 quarters ahead (ρ = -0.17): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.161 and 0.457 (latest 0.253) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected ?, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.475 at h=1), so the data say nothing reliable about direction.
- The correlation peaks with the target 9 quarters ahead (ρ = -0.15): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.263 and 0.394 (latest 0.176) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected +, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.339 at h=3), so the data say nothing reliable about direction. Theory expects a positive sign: more people mean more output and consumption.
- The correlation peaks with the variable 1 quarter ahead (ρ = 0.15), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.156 and 0.365 (latest 0.187) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected +, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.114 at h=12), so the data say nothing reliable about direction. Theory expects a positive sign: newcomers take time to find work, so faster population growth raises unemployment.
- The correlation peaks with the target 9 quarters ahead (ρ = 0.13): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.286 and 0.227 (latest -0.194) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected ?, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.123 at h=6), so the data say nothing reliable about direction.
- The correlation peaks with the target 5 quarters ahead (ρ = -0.20): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.154 and 0.269 (latest -0.067) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (second difference), a shock fades by half in 0.3 quarters. That is fast: period-to-period moves are mostly noise, and the information is in the cumulated change, not the latest print.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 147 |
| Span | 1990-01-01 → 2026-07-01 |
| Frequency | quarterly (median gap 91.0 days) |
| Missing periods | 0 |
| Gaps | 0 |
| Duplicate dates | 0 |
| Longest flat run | 0 |
| Last observation | 2026-07-01 (1.0 periods ago) |
| Publication lag | 84 days |

## 2. Transform choice

Transforms defined for this series: `level`, `log`, `diff`, `log_diff`, `pct`, `saar`, `yoy`, `diff2`.

Analysis below uses **`diff2`** (second difference).

## 3. Stationarity and order of integration

**I(2)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 1.0000 | no | 0.0100 | non-stationary (both tests agree) |
| `diff` | 0.9755 | no | 0.0221 | non-stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.500 |
| Trend strength | 1.000 |
| Seasonal dummy F-test p | 0.0000 |
| Verdict | moderate seasonality — check whether the source is already SA |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | -0.097 |
| Shock half-life | 0.3 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0000 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 147 | 33,648,074.014 | 3,966,705.996 | 27,463,550.000 | 33,127,394.000 | 41,798,407.000 | 0.39 |
| pre-2020 | 120 | 32,255,609.950 | 2,859,375.006 | 27,463,550.000 | 32,056,609.000 | 37,828,162.000 | 0.16 |
| 2020-2021 | 8 | 38,111,590.375 | 169,794.471 | 37,928,208.000 | 38,043,464.500 | 38,462,457.000 | 1.14 |
| post-2022 | 19 | 40,563,208.579 | 1,142,716.170 | 38,559,788.000 | 40,912,561.000 | 41,798,407.000 | -0.51 |

### `diff2`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 145 | -160.469 | 53,999.828 | -185,334.000 | 16,319.000 | 149,388.000 | -0.71 |
| pre-2020 | 118 | 898.780 | 43,167.678 | -109,394.000 | 17,878.500 | 80,965.000 | -0.91 |
| 2020-2021 | 8 | 1,615.750 | 71,206.534 | -109,621.000 | -2,497.000 | 123,647.000 | 0.16 |
| post-2022 | 19 | -7,486.842 | 95,802.979 | -185,334.000 | 8,497.000 | 149,388.000 | -0.33 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

15 observations (10.34%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 2024-01-01 | -185,334.000 | -7.69 |
| 2025-01-01 | -147,711.000 | -6.26 |
| 2023-01-01 | -134,386.000 | -5.75 |
| 2022-01-01 | -125,262.000 | -5.40 |
| 2026-01-01 | -122,166.000 | -5.28 |
| 2022-07-01 | 149,388.000 | 5.08 |
| 2020-01-01 | -109,621.000 | -4.81 |
| 2019-01-01 | -109,394.000 | -4.80 |
| 2015-01-01 | -105,501.000 | -4.65 |
| 2023-07-01 | 131,456.000 | 4.39 |
| 2018-01-01 | -97,496.000 | -4.34 |
| 2011-01-01 | -92,527.000 | -4.15 |

CUSUM test on recursive residuals: p = 0.9098 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 0.20 | 0.8152 | no |
| COVID-19 shock | 0.28 | 0.7587 | no |
| 2022 tightening cycle | 0.46 | 0.6327 | no |

**no break detected at the tested dates**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | -9 | -0.168 | 0.140 | 0.4850 | 1.0078 @ h=6 |
| CPI-trim, y/y % | -9 | -0.146 | 0.075 | 0.0353 | 1.0068 @ h=6 |
| Monthly real GDP by industry, y/y % | 1 | 0.148 | 0.126 | 0.3775 | 1.0054 @ h=12 |
| Unemployment rate (SA) | -9 | 0.133 | -0.058 | 0.0895 | 1.0042 @ h=12 |
| Target for the overnight rate | -5 | -0.199 | -0.045 | 0.0363 | 0.9906 @ h=1 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.17 (lags by 9 periods); no Granger causality (best p=0.485); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at quarterly frequency · 127 overlapping observations (1995-01-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.728 | 0.728 | 0.000 | 0.20 | 1.022 |
| 3 | 0.204 | 0.204 | 0.000 | 0.15 | 1.012 |
| 6 | 0.004 | 0.004 | 0.000 | -0.30 | 1.008 |
| 12 | 0.003 | 0.003 | 0.000 | -0.15 | 1.011 |

Rolling 5-year correlation ranges -0.161 to 0.457 (latest 0.253) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.15 (lags by 9 periods); Granger-causes at lag 12 (p=0.0353); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet CPI_TRIM · aligned at quarterly frequency · 127 overlapping observations (1995-01-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.913 | 0.913 | 0.001 | 0.71 | 1.015 |
| 3 | 0.554 | 0.554 | 0.000 | -0.26 | 1.010 |
| 6 | 0.214 | 0.214 | 0.000 | 0.04 | 1.007 |
| 12 | 0.045 | 0.045 | 0.000 | -0.28 | 1.012 |

Rolling 5-year correlation ranges -0.263 to 0.394 (latest 0.176) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.15 (leads by 1 periods); no Granger causality (best p=0.3775); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at quarterly frequency · 115 overlapping observations (1998-01-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.429 | 0.433 | 0.004 | 0.73 | 1.011 |
| 3 | 0.020 | 0.025 | 0.006 | -0.96 | 1.007 |
| 6 | 0.021 | 0.021 | 0.000 | 0.27 | 1.011 |
| 12 | 0.001 | 0.001 | 0.000 | -0.04 | 1.005 |

Rolling 5-year correlation ranges -0.156 to 0.365 (latest 0.187) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.13 (lags by 9 periods); no Granger causality (best p=0.0895); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at quarterly frequency · 145 overlapping observations (1990-07-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.816 | 0.820 | 0.004 | -1.04 | 1.010 |
| 3 | 0.581 | 0.582 | 0.001 | 0.59 | 1.009 |
| 6 | 0.310 | 0.310 | 0.000 | 0.06 | 1.006 |
| 12 | 0.170 | 0.173 | 0.003 | 1.58 | 1.004 |

Rolling 5-year correlation ranges -0.286 to 0.227 (latest -0.194) — unstable.


### Target for the overnight rate

peak |ρ| = 0.20 (lags by 5 periods); Granger-causes at lag 10 (p=0.0363); beats the AR benchmark out-of-sample at h=[1]; relationship unstable over time

Source: Valet V39079 · aligned at quarterly frequency · 70 overlapping observations (2009-04-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.936 | 0.939 | 0.004 | 1.46 | 0.991 |
| 3 | 0.616 | 0.620 | 0.004 | 1.15 | 1.023 |
| 6 | 0.158 | 0.177 | 0.019 | 1.54 | 1.018 |
| 12 | 0.000 | 0.001 | 0.001 | 0.39 | — |

Rolling 5-year correlation ranges -0.154 to 0.269 (latest -0.067) — unstable.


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
