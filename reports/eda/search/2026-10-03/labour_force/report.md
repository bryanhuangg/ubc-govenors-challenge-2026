# EDA — LABOUR_FORCE

*Generated 2026-10-03T10:25:01 · Statistics Canada · v2062810 (table 14100287)*

> Canada;Labour force;Total - Gender;15 years and over;Estimate;Seasonally adjusted

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Target for the overnight rate, Total CPI inflation, y/y %, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 3 clear passes (Total CPI inflation, y/y %; Unemployment rate (SA); Target for the overnight rate), 2 marginal passes (CPI-trim, y/y %; Monthly real GDP by industry, y/y %).

*Why:* Passes for 5 of 5 target(s). Strongest evidence is for Target for the overnight rate: it leads it by 3 months with |ρ| = 0.48, above the 0.3 floor; it beats the AR benchmark out of sample at h=[12] (best RMSE ratio 0.991, a 0.9% gain). Also a clear pass for Total CPI inflation, y/y %; Unemployment rate (SA). Marginal for CPI-trim, y/y %: the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate. Marginal for Monthly real GDP by industry, y/y %: the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate.

|  |  |
|---|---|
| Enter the model as | `yoy` — % change, year over year |
| Why | I(1) in levels; y/y is stationary and is the presentation convention |
| Series read as | index or price level (forced by --units level) |
| Order of integration | I(1) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | monthly |
| History | 36.6 years (1990-01-01 → 2026-08-01, n=440) |

**Strengths**

- leads Total CPI inflation, y/y % by 1 periods (|ρ|=0.33)
- beats the AR benchmark for CPI-trim, y/y % at h=[1, 3]
- beats the AR benchmark for Monthly real GDP by industry, y/y % at h=[3, 6, 12]
- leads Unemployment rate (SA) by 1 periods (|ρ|=0.45)
- leads Target for the overnight rate by 3 periods (|ρ|=0.48)
- beats the AR benchmark for Target for the overnight rate at h=[12]

### How this verdict was reached

A variable passes for a target when ANY of the three tests below holds. Passing at least one target gives KEEP, passing none gives WEAK, and a correlation above 0.9 with something already on the shortlist downgrades KEEP to KEEP ONE.

| Test | Passes when | Threshold set in |
|---|---|---|
| Leads the target | peak \|correlation\| >= 0.3 at a positive lead | config.LEAD_CORR |
| Beats the AR benchmark | out-of-sample RMSE ratio < 1.0 at one or more horizons | relationships.oos_gain (fixed at 1.0) |
| Granger causality | lowest p-value across the tested lags < 0.05 | relationships.granger (fixed at 0.05) |

| Target | Leads | Beats AR benchmark | Granger | Result |
|---|---|---|---|---|
| Total CPI inflation, y/y % | yes — ρ=0.33 at lead 1 | no — best ratio 1.003 | yes — p=0.0000 at lag 4 | **PASS** |
| CPI-trim, y/y % | no — ρ=0.34 at lead -12 | yes — best ratio 0.999 (h=[1, 3]) | yes — p=0.0004 at lag 8 | PASS (marginal) |
| Monthly real GDP by industry, y/y % | no — ρ=0.61 at lead 0 | yes — best ratio 0.991 (h=[3, 6, 12]) | yes — p=0.0019 at lag 11 | PASS (marginal) |
| Unemployment rate (SA) | yes — ρ=-0.45 at lead 1 | no — best ratio 1.021 | yes — p=0.0012 at lag 4 | **PASS** |
| Target for the overnight rate | yes — ρ=0.48 at lead 3 | yes — best ratio 0.991 (h=[12]) | no — p=0.0925 at lag 2 | **PASS** |

Passed 5 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** Number of people employed or looking for work, thousands, seasonally adjusted, monthly from 1976. Enters as year-over-year growth.

**Channel.** Labour supply growth sets the job growth needed to hold unemployment steady and sets potential output. The 2022-24 immigration surge is the recent example: fast labour-force growth raised unemployment without weaker demand.

**Typical lead.** Supply effects on wages and prices take a year or more.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected -, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.176 at h=6), so the data say nothing reliable about direction. Theory expects a negative sign: faster labour supply growth relieves wage pressure.
- The correlation peaks with the variable 1 month ahead (ρ = 0.33), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.498 and 0.744 (latest -0.156) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected -, observed +: contradicts)

- A rise in the variable is followed by a higher target 1 month later (HAC t = 2.23, p = 0.025). **Counter-intuitive:** theory expects a negative sign (faster labour supply growth relieves wage pressure in core). The usual explanation: population growth adds demand for shelter, a large core component. Expect a Q&A question on this.
- The correlation peaks with the target 12 months ahead (ρ = 0.34): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.638 and 0.657 (latest 0.105) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected +, observed -: contradicts)

- A rise in the variable is followed by a lower target 3 months later (HAC t = -3.18, p = 0.002). **Counter-intuitive:** theory expects a positive sign (more workers raise output even when output per worker is flat). Check for a common driver or the policy reaction function before relying on it. Expect a Q&A question on this.
- The correlation peaks in the same period (ρ = 0.61): the variable moves with the target, which helps nowcast it more than forecast it.
- The 5-year rolling correlation swings between -0.658 and 0.961 (latest -0.13) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected +, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.440 at h=1), so the data say nothing reliable about direction. Theory expects a positive sign: when supply grows faster than hiring, unemployment rises.
- The correlation peaks with the variable 1 month ahead (ρ = -0.45), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.938 and 0.733 (latest -0.203) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected -, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.082 at h=12), so the data say nothing reliable about direction. Theory expects a negative sign: a supply expansion lets the Bank keep rates lower for the same growth.
- The correlation peaks with the variable 3 months ahead (ρ = 0.48), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.161 and 0.667 (latest 0.667) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (% change, year over year), a shock fades by half in 3.6 months. Shocks are moderately persistent and play out within about a year.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 440 |
| Span | 1990-01-01 → 2026-08-01 |
| Frequency | monthly (median gap 31.0 days) |
| Missing periods | 0 |
| Gaps | 0 |
| Duplicate dates | 0 |
| Longest flat run | 1 |
| Last observation | 2026-08-01 (2.0 periods ago) |
| Publication lag | 34 days |

## 2. Transform choice

Transforms defined for this series: `level`, `log`, `diff`, `log_diff`, `pct`, `saar`, `yoy`, `diff2`.

Analysis below uses **`yoy`** (% change, year over year).

## 3. Stationarity and order of integration

**I(1)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.9980 | no | 0.0100 | non-stationary (both tests agree) |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.087 |
| Trend strength | 0.998 |
| Seasonal dummy F-test p | 0.3083 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.824 |
| Shock half-life | 3.6 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0000 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 440 | 17,840.899 | 2,458.487 | 14,159.900 | 18,092.050 | 22,697.700 | 0.13 |
| pre-2020 | 360 | 17,051.357 | 1,934.214 | 14,159.900 | 17,232.050 | 20,326.200 | -0.05 |
| 2020-2021 | 24 | 20,258.846 | 488.641 | 18,631.600 | 20,394.600 | 20,741.200 | -2.09 |
| post-2022 | 56 | 21,880.263 | 692.237 | 20,630.700 | 22,061.700 | 22,697.700 | -0.42 |

### `yoy`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 428 | 1.310 | 1.086 | -7.802 | 1.262 | 9.228 | -0.58 |
| pre-2020 | 348 | 1.217 | 0.659 | -0.455 | 1.205 | 3.308 | 0.38 |
| 2020-2021 | 24 | 0.768 | 3.255 | -7.802 | 0.859 | 9.228 | -0.09 |
| post-2022 | 56 | 2.123 | 1.059 | 0.088 | 2.311 | 3.795 | -0.31 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

5 observations (1.17%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 2020-04-01 | -7.802 | -12.63 |
| 2021-04-01 | 9.228 | 11.10 |
| 2020-05-01 | -5.152 | -8.94 |
| 2021-05-01 | 6.134 | 6.79 |
| 2020-03-01 | -1.909 | -4.42 |

CUSUM test on recursive residuals: p = 0.1422 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 1.67 | 0.1897 | no |
| COVID-19 shock | 2.90 | 0.0561 | no |
| 2022 tightening cycle | 2.81 | 0.0610 | no |

**no break detected at the tested dates**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | 1 | 0.326 | 0.320 | 0.0000 | 1.0033 @ h=6 |
| CPI-trim, y/y % | -12 | 0.337 | 0.290 | 0.0004 | 0.9987 @ h=3 |
| Monthly real GDP by industry, y/y % | 0 | 0.605 | 0.605 | 0.0019 | 0.9911 @ h=3 |
| Unemployment rate (SA) | 1 | -0.452 | -0.441 | 0.0012 | 1.0212 @ h=12 |
| Target for the overnight rate | 3 | 0.479 | 0.470 | 0.0925 | 0.9908 @ h=12 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.33 (leads by 1 periods); Granger-causes at lag 4 (p=0.0); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at monthly frequency · 380 overlapping observations (1995-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.887 | 0.887 | 0.001 | 1.22 | 1.006 |
| 3 | 0.654 | 0.656 | 0.002 | 1.31 | 1.004 |
| 6 | 0.379 | 0.387 | 0.008 | 1.35 | 1.003 |
| 12 | 0.047 | 0.052 | 0.005 | 0.54 | 1.012 |

Rolling 5-year correlation ranges -0.498 to 0.744 (latest -0.156) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.34 (lags by 12 periods); Granger-causes at lag 8 (p=0.0004); beats the AR benchmark out-of-sample at h=[1, 3]; relationship unstable over time

Source: Valet CPI_TRIM · aligned at monthly frequency · 380 overlapping observations (1995-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.971 | 0.971 | 0.001 | 2.23 | 0.999 |
| 3 | 0.897 | 0.899 | 0.002 | 1.73 | 0.999 |
| 6 | 0.724 | 0.728 | 0.004 | 1.28 | 1.001 |
| 12 | 0.384 | 0.391 | 0.007 | 0.70 | 1.009 |

Rolling 5-year correlation ranges -0.638 to 0.657 (latest 0.105) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.61 (moves contemporaneously with periods); Granger-causes at lag 11 (p=0.0019); beats the AR benchmark out-of-sample at h=[3, 6, 12]; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at monthly frequency · 343 overlapping observations (1998-01-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.774 | 0.775 | 0.001 | -1.22 | 1.018 |
| 3 | 0.321 | 0.341 | 0.020 | -3.18 | 0.991 |
| 6 | 0.126 | 0.134 | 0.008 | -1.70 | 0.998 |
| 12 | 0.027 | 0.061 | 0.034 | -1.44 | 0.994 |

Rolling 5-year correlation ranges -0.658 to 0.961 (latest -0.13) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.45 (leads by 1 periods); Granger-causes at lag 4 (p=0.0012); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at monthly frequency · 428 overlapping observations (1991-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.951 | 0.951 | 0.001 | -0.77 | 1.028 |
| 3 | 0.796 | 0.796 | 0.000 | 0.10 | 1.026 |
| 6 | 0.666 | 0.666 | 0.001 | 0.34 | 1.027 |
| 12 | 0.473 | 0.474 | 0.001 | 0.36 | 1.021 |

Rolling 5-year correlation ranges -0.938 to 0.733 (latest -0.203) — unstable.


### Target for the overnight rate

peak |ρ| = 0.48 (leads by 3 periods); no Granger causality (best p=0.0925); beats the AR benchmark out-of-sample at h=[12]; relationship unstable over time

Source: Valet V39079 · aligned at monthly frequency · 209 overlapping observations (2009-04-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.990 | 0.990 | 0.000 | 1.09 | 1.053 |
| 3 | 0.931 | 0.931 | 0.000 | 0.94 | 1.017 |
| 6 | 0.785 | 0.787 | 0.002 | 0.94 | 1.005 |
| 12 | 0.433 | 0.449 | 0.017 | 1.74 | 0.991 |

Rolling 5-year correlation ranges -0.161 to 0.667 (latest 0.667) — unstable.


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
