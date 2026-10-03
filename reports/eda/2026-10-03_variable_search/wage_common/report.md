# EDA — WAGE_COMMON

*Generated 2026-10-03T10:24:00 · Bank of Canada Valet · INDINF_WC_Q*

> Wage-common

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 2 marginal passes (CPI-trim, y/y %; Monthly real GDP by industry, y/y %), 3 fails (Total CPI inflation, y/y %; Unemployment rate (SA); Target for the overnight rate). Every pass is marginal, so this is the weakest kind of KEEP.

*Why:* Passes for 2 of 5 target(s). Marginal for CPI-trim, y/y %: the pass rests only on Granger, so it would not survive a stricter gate. Marginal for Monthly real GDP by industry, y/y %: the pass rests only on Granger, so it would not survive a stricter gate. Fails all three tests for Total CPI inflation, y/y %; Unemployment rate (SA); Target for the overnight rate. Every pass is marginal, so treat this KEEP as provisional.

|  |  |
|---|---|
| Enter the model as | `diff` — first difference |
| Why | already expressed as a rate and I(1) in levels; the first difference is the change in percentage points, which is how the Bank discusses it |
| Series read as | percent (forced by --units percent) |
| Order of integration | I(1) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | quarterly |
| History | 26.5 years (1998-01-01 → 2024-07-01, n=107) |

**Red flags**

- last observation is 9.1 periods old — check if discontinued

### How this verdict was reached

A variable passes for a target when ANY of the three tests below holds. Passing at least one target gives KEEP, passing none gives WEAK, and a correlation above 0.9 with something already on the shortlist downgrades KEEP to KEEP ONE.

| Test | Passes when | Threshold set in |
|---|---|---|
| Leads the target | peak \|correlation\| >= 0.3 at a positive lead | config.LEAD_CORR |
| Beats the AR benchmark | out-of-sample RMSE ratio < 1.0 at one or more horizons | relationships.oos_gain (fixed at 1.0) |
| Granger causality | lowest p-value across the tested lags < 0.05 | relationships.granger (fixed at 0.05) |

| Target | Leads | Beats AR benchmark | Granger | Result |
|---|---|---|---|---|
| Total CPI inflation, y/y % | no — ρ=0.12 at lead -9 | no — best ratio 1.014 | no — p=0.3592 at lag 8 | fail |
| CPI-trim, y/y % | no — ρ=0.14 at lead 10 | no — best ratio 1.010 | yes — p=0.0041 at lag 8 | PASS (marginal) |
| Monthly real GDP by industry, y/y % | no — ρ=-0.29 at lead 0 | no — best ratio 1.006 | yes — p=0.0155 at lag 2 | PASS (marginal) |
| Unemployment rate (SA) | no — ρ=-0.21 at lead -1 | no — best ratio 1.010 | no — p=0.6217 at lag 11 | fail |
| Target for the overnight rate | no — ρ=-0.10 at lead 8 | no — best ratio 1.005 | no — | fail |

Passed 2 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** The Bank's estimate of the common component of four wage measures (LFS, SEPH, productivity accounts, national accounts), year-over-year, quarterly from 1998. Last published for 2024Q3.

**Channel.** Filters measurement noise out of wage growth to show underlying labour-cost pressure. The Bank's own summary wage measure, but it is published with a long lag and has stopped.

**Typical lead.** Unit costs pass into core prices over 2 to 4 quarters.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected +, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.627 at h=1), so the data say nothing reliable about direction. Theory expects a positive sign: underlying wage growth raises service prices.
- The correlation peaks with the target 9 quarters ahead (ρ = 0.12): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.565 and 0.264 (latest -0.068) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected +, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.256 at h=12), so the data say nothing reliable about direction. Theory expects a positive sign: wage growth above productivity raises unit costs and core prices.
- The correlation peaks with the variable 10 quarters ahead (ρ = 0.14), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.571 and 0.066 (latest -0.01) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected ?, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.056 at h=1), so the data say nothing reliable about direction.
- The correlation peaks in the same period (ρ = -0.29): the variable moves with the target, which helps nowcast it more than forecast it.
- The 5-year rolling correlation swings between -0.709 and 0.607 (latest -0.549) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected -, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.576 at h=12), so the data say nothing reliable about direction. Theory expects a negative sign: wages rise when the labour market is tight.
- The correlation peaks with the target 1 quarter ahead (ρ = -0.21): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.449 and 0.737 (latest 0.183) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.485 at h=3), so the data say nothing reliable about direction. Theory expects a positive sign: the Bank tightens against wage growth above productivity.
- The correlation peaks with the variable 8 quarters ahead (ρ = -0.10), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.267 and 0.655 (latest 0.008) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (first difference), a shock fades by half in 0.2 quarters. That is fast: period-to-period moves are mostly noise, and the information is in the cumulated change, not the latest print.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 107 |
| Span | 1998-01-01 → 2024-07-01 |
| Frequency | quarterly (median gap 91.0 days) |
| Missing periods | 0 |
| Gaps | 0 |
| Duplicate dates | 0 |
| Longest flat run | 1 |
| Last observation | 2024-07-01 (9.1 periods ago) |
| Publication lag | — |

## 2. Transform choice

Transforms defined for this series: `level`, `log`, `diff`, `log_diff`, `pct`, `saar`, `yoy`, `diff2`.

Analysis below uses **`diff`** (first difference).

## 3. Stationarity and order of integration

**I(1)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.3480 | no | 0.1000 | conflicting (ADF says unit root, KPSS says stationary) — treat as borderline |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.000 |
| Trend strength | 0.622 |
| Seasonal dummy F-test p | 0.9823 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.017 |
| Shock half-life | 0.2 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0024 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 107 | 2.656 | 0.672 | 0.700 | 2.700 | 5.300 | 0.24 |
| pre-2020 | 88 | 2.541 | 0.585 | 0.700 | 2.500 | 3.900 | -0.50 |
| 2020-2021 | 8 | 3.362 | 1.242 | 1.400 | 3.450 | 5.300 | -0.01 |
| post-2022 | 11 | 3.064 | 0.196 | 2.700 | 3.000 | 3.400 | -0.13 |

### `diff`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 106 | 0.009 | 0.445 | -2.300 | 0.000 | 2.100 | -0.36 |
| pre-2020 | 87 | 0.003 | 0.299 | -0.800 | 0.000 | 0.700 | -0.05 |
| 2020-2021 | 8 | 0.000 | 1.313 | -2.300 | 0.150 | 2.100 | -0.19 |
| post-2022 | 11 | 0.064 | 0.320 | -0.500 | 0.100 | 0.500 | -0.21 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

2 observations (1.89%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 2021-04-01 | -2.300 | -7.76 |
| 2020-04-01 | 2.100 | 7.08 |

CUSUM test on recursive residuals: p = 0.9248 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 0.93 | 0.3968 | no |
| COVID-19 shock | 2.23 | 0.1127 | no |
| 2022 tightening cycle | 0.77 | 0.4644 | no |

**no break detected at the tested dates**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | -9 | 0.120 | -0.064 | 0.3592 | 1.014 @ h=12 |
| CPI-trim, y/y % | 10 | 0.136 | -0.040 | 0.0041 | 1.0102 @ h=12 |
| Monthly real GDP by industry, y/y % | 0 | -0.289 | -0.289 | 0.0155 | 1.0055 @ h=12 |
| Unemployment rate (SA) | -1 | -0.208 | 0.126 | 0.6217 | 1.0098 @ h=3 |
| Target for the overnight rate | 8 | -0.099 | 0.018 | — | 1.0051 @ h=3 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.12 (lags by 9 periods); no Granger causality (best p=0.3592); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at quarterly frequency · 106 overlapping observations (1998-04-01 → 2024-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.737 | 0.737 | 0.001 | -0.49 | 1.028 |
| 3 | 0.202 | 0.203 | 0.001 | -0.27 | 1.028 |
| 6 | 0.002 | 0.003 | 0.001 | -0.15 | 1.051 |
| 12 | 0.004 | 0.004 | 0.001 | 0.31 | 1.014 |

Rolling 5-year correlation ranges -0.565 to 0.264 (latest -0.068) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.14 (leads by 10 periods); Granger-causes at lag 8 (p=0.0041); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet CPI_TRIM · aligned at quarterly frequency · 106 overlapping observations (1998-04-01 → 2024-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.916 | 0.917 | 0.001 | -0.70 | 1.014 |
| 3 | 0.552 | 0.553 | 0.001 | -0.32 | 1.032 |
| 6 | 0.186 | 0.188 | 0.002 | -0.30 | 1.042 |
| 12 | 0.037 | 0.044 | 0.007 | 1.14 | 1.010 |

Rolling 5-year correlation ranges -0.571 to 0.066 (latest -0.01) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.29 (moves contemporaneously with periods); Granger-causes at lag 2 (p=0.0155); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at quarterly frequency · 106 overlapping observations (1998-04-01 → 2024-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.425 | 0.439 | 0.014 | 1.91 | 1.021 |
| 3 | 0.018 | 0.018 | 0.000 | -0.08 | 1.022 |
| 6 | 0.024 | 0.025 | 0.000 | 0.11 | 1.007 |
| 12 | 0.001 | 0.018 | 0.016 | -0.97 | 1.006 |

Rolling 5-year correlation ranges -0.709 to 0.607 (latest -0.549) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.21 (lags by 1 periods); no Granger causality (best p=0.6217); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at quarterly frequency · 106 overlapping observations (1998-04-01 → 2024-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.540 | 0.540 | 0.000 | -0.02 | 1.041 |
| 3 | 0.142 | 0.143 | 0.000 | -0.22 | 1.010 |
| 6 | 0.010 | 0.012 | 0.002 | -0.34 | 1.022 |
| 12 | 0.027 | 0.029 | 0.002 | 0.56 | 1.012 |

Rolling 5-year correlation ranges -0.449 to 0.737 (latest 0.183) — unstable.


### Target for the overnight rate

peak |ρ| = 0.10 (leads by 8 periods); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet V39079 · aligned at quarterly frequency · 62 overlapping observations (2009-04-01 → 2024-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.937 | 0.937 | 0.000 | -0.20 | 1.013 |
| 3 | 0.610 | 0.612 | 0.002 | 0.70 | 1.005 |
| 6 | 0.150 | 0.151 | 0.001 | -0.31 | 1.027 |
| 12 | 0.000 | 0.001 | 0.001 | -0.27 | — |

Rolling 5-year correlation ranges -0.267 to 0.655 (latest 0.008) — unstable.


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
