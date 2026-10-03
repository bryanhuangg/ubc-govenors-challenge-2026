# EDA — WAGE_LFS

*Generated 2026-10-03T10:23:16 · Statistics Canada · v2132579 (table 14100063)*

> Canada;Average hourly wage rate;Both full- and part-time employees;Total employees, all industries;Total - Gender;15 years and over

## Verdict

**KEEP — informative for: Monthly real GDP by industry, y/y %, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 2 marginal passes (Monthly real GDP by industry, y/y %; Unemployment rate (SA)), 3 fails (Total CPI inflation, y/y %; CPI-trim, y/y %; Target for the overnight rate). Every pass is marginal, so this is the weakest kind of KEEP.

*Why:* Passes for 2 of 5 target(s). Marginal for Monthly real GDP by industry, y/y %: the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate. Marginal for Unemployment rate (SA): the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate. Fails all three tests for Total CPI inflation, y/y %; CPI-trim, y/y %; Target for the overnight rate. Every pass is marginal, so treat this KEEP as provisional.

|  |  |
|---|---|
| Enter the model as | `diff2` — second difference |
| Why | level and first difference both look non-stationary |
| Series read as | index or price level (forced by --units price) |
| Order of integration | I(2) |
| Seasonality | moderate seasonality — check whether the source is already SA |
| Frequency | monthly |
| History | 29.6 years (1997-01-01 → 2026-08-01, n=356) |

**Strengths**

- beats the AR benchmark for Monthly real GDP by industry, y/y % at h=[1]
- beats the AR benchmark for Unemployment rate (SA) at h=[1, 3]

### How this verdict was reached

A variable passes for a target when ANY of the three tests below holds. Passing at least one target gives KEEP, passing none gives WEAK, and a correlation above 0.9 with something already on the shortlist downgrades KEEP to KEEP ONE.

| Test | Passes when | Threshold set in |
|---|---|---|
| Leads the target | peak \|correlation\| >= 0.3 at a positive lead | config.LEAD_CORR |
| Beats the AR benchmark | out-of-sample RMSE ratio < 1.0 at one or more horizons | relationships.oos_gain (fixed at 1.0) |
| Granger causality | lowest p-value across the tested lags < 0.05 | relationships.granger (fixed at 0.05) |

| Target | Leads | Beats AR benchmark | Granger | Result |
|---|---|---|---|---|
| Total CPI inflation, y/y % | no — ρ=0.03 at lead -1 | no — best ratio 1.004 | no — p=0.3969 at lag 1 | fail |
| CPI-trim, y/y % | no — ρ=-0.01 at lead -5 | no — best ratio 1.004 | no — p=0.5733 at lag 1 | fail |
| Monthly real GDP by industry, y/y % | no — ρ=-0.13 at lead 11 | yes — best ratio 0.995 (h=[1]) | yes — p=0.0002 at lag 11 | PASS (marginal) |
| Unemployment rate (SA) | no — ρ=-0.12 at lead -1 | yes — best ratio 0.995 (h=[1, 3]) | yes — p=0.0007 at lag 1 | PASS (marginal) |
| Target for the overnight rate | no — ρ=-0.02 at lead -3 | no — best ratio 1.004 | no — p=0.1605 at lag 5 | fail |

Passed 2 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** Average hourly wage rate of all employees, all industries, from the Labour Force Survey, monthly from 1997, not seasonally adjusted. Enters as year-over-year growth.

**Channel.** Wages are firms' largest cost. Wage growth above productivity raises unit costs and core inflation, the second-round channel through which an external shock becomes persistent. The LFS measure is timely but shifts with the mix of jobs, which inflates it in recessions.

**Typical lead.** Unit costs pass into core prices over 2 to 4 quarters.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected +, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.470 at h=1), so the data say nothing reliable about direction. Theory expects a positive sign: wage growth raises service prices and signals a tight labour market.
- The correlation peaks with the target 1 month ahead (ρ = 0.03): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.177 and 0.184 (latest -0.003) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected +, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.596 at h=1), so the data say nothing reliable about direction. Theory expects a positive sign: wage growth above productivity raises unit costs and core prices.
- The correlation peaks with the target 5 months ahead (ρ = -0.01): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.108 and 0.118 (latest 0.03) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected ?, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.068 at h=1), so the data say nothing reliable about direction.
- The correlation peaks with the variable 11 months ahead (ρ = -0.13), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.327 and 0.285 (latest 0.039) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected -, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.148 at h=1), so the data say nothing reliable about direction. Theory expects a negative sign: wages rise when the labour market is tight and unemployment is heading down.
- The correlation peaks with the target 1 month ahead (ρ = -0.12): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.308 and 0.277 (latest 0.018) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.527 at h=3), so the data say nothing reliable about direction. Theory expects a positive sign: the Bank treats wage growth above productivity as a second-round risk and tightens.
- The correlation peaks with the target 3 months ahead (ρ = -0.02): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.125 and 0.133 (latest 0.015) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (second difference), a shock fades by half in 0.6 months. That is fast: period-to-period moves are mostly noise, and the information is in the cumulated change, not the latest print.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 356 |
| Span | 1997-01-01 → 2026-08-01 |
| Frequency | monthly (median gap 31.0 days) |
| Missing periods | 0 |
| Gaps | 0 |
| Duplicate dates | 0 |
| Longest flat run | 2 |
| Last observation | 2026-08-01 (2.0 periods ago) |
| Publication lag | 34 days |

## 2. Transform choice

Transforms defined for this series: `level`, `log`, `diff`, `log_diff`, `pct`, `saar`, `yoy`, `diff2`.

Analysis below uses **`diff2`** (second difference).

## 3. Stationarity and order of integration

**I(2)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 1.0000 | no | 0.0100 | non-stationary (both tests agree) |
| `diff` | 0.0032 | yes | 0.0118 | conflicting (ADF says stationary, KPSS disagrees) — likely trend-stationary or near-unit-root |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.519 |
| Trend strength | 0.999 |
| Seasonal dummy F-test p | 0.0000 |
| Verdict | moderate seasonality — check whether the source is already SA |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | -0.293 |
| Shock half-life | 0.6 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0000 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 356 | 24.234 | 6.224 | 15.350 | 23.840 | 37.770 | 0.42 |
| pre-2020 | 276 | 21.572 | 4.052 | 15.350 | 21.685 | 28.660 | 0.04 |
| 2020-2021 | 24 | 30.376 | 0.568 | 28.950 | 30.405 | 31.200 | -0.88 |
| post-2022 | 56 | 34.721 | 1.950 | 31.450 | 34.920 | 37.770 | -0.18 |

### `diff2`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 354 | -0.000 | 0.231 | -1.430 | 0.010 | 0.650 | -0.77 |
| pre-2020 | 274 | -0.000 | 0.196 | -0.570 | 0.000 | 0.550 | -0.14 |
| 2020-2021 | 24 | 0.011 | 0.463 | -1.430 | 0.125 | 0.650 | -1.33 |
| post-2022 | 56 | -0.007 | 0.250 | -0.570 | 0.005 | 0.490 | -0.25 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

1 observations (0.28%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 2020-05-01 | -1.430 | -7.19 |

CUSUM test on recursive residuals: p = 0.9982 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 0.28 | 0.7580 | no |
| COVID-19 shock | 1.42 | 0.2434 | no |
| 2022 tightening cycle | 0.15 | 0.8626 | no |

**no break detected at the tested dates**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | -1 | 0.029 | 0.004 | 0.3969 | 1.0041 @ h=12 |
| CPI-trim, y/y % | -5 | -0.011 | 0.007 | 0.5733 | 1.0036 @ h=6 |
| Monthly real GDP by industry, y/y % | 11 | -0.130 | 0.056 | 0.0002 | 0.995 @ h=1 |
| Unemployment rate (SA) | -1 | -0.118 | -0.069 | 0.0007 | 0.995 @ h=1 |
| Target for the overnight rate | -3 | -0.024 | 0.008 | 0.1605 | 1.0042 @ h=3 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.03 (lags by 1 periods); no Granger causality (best p=0.3969); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at monthly frequency · 354 overlapping observations (1997-03-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.890 | 0.890 | 0.000 | -0.72 | 1.007 |
| 3 | 0.662 | 0.662 | 0.000 | -0.02 | 1.008 |
| 6 | 0.386 | 0.386 | 0.000 | 0.12 | 1.006 |
| 12 | 0.047 | 0.048 | 0.000 | -0.50 | 1.004 |

Rolling 5-year correlation ranges -0.177 to 0.184 (latest -0.003) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.01 (lags by 5 periods); no Granger causality (best p=0.5733); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet CPI_TRIM · aligned at monthly frequency · 354 overlapping observations (1997-03-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.971 | 0.971 | 0.000 | -0.53 | 1.004 |
| 3 | 0.900 | 0.900 | 0.000 | -0.47 | 1.004 |
| 6 | 0.727 | 0.727 | 0.000 | -0.15 | 1.004 |
| 12 | 0.380 | 0.380 | 0.000 | -0.48 | 1.005 |

Rolling 5-year correlation ranges -0.108 to 0.118 (latest 0.03) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.13 (leads by 11 periods); Granger-causes at lag 11 (p=0.0002); beats the AR benchmark out-of-sample at h=[1]; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at monthly frequency · 343 overlapping observations (1998-01-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.774 | 0.781 | 0.006 | -1.82 | 0.995 |
| 3 | 0.321 | 0.323 | 0.001 | -0.79 | 1.006 |
| 6 | 0.126 | 0.126 | 0.000 | -0.36 | 1.006 |
| 12 | 0.027 | 0.028 | 0.001 | -0.92 | 1.007 |

Rolling 5-year correlation ranges -0.327 to 0.285 (latest 0.039) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.12 (lags by 1 periods); Granger-causes at lag 1 (p=0.0007); beats the AR benchmark out-of-sample at h=[1, 3]; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at monthly frequency · 354 overlapping observations (1997-03-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.887 | 0.890 | 0.004 | 1.45 | 0.995 |
| 3 | 0.540 | 0.545 | 0.005 | 1.43 | 1.000 |
| 6 | 0.303 | 0.304 | 0.000 | 0.32 | 1.006 |
| 12 | 0.066 | 0.066 | 0.000 | 1.07 | 1.003 |

Rolling 5-year correlation ranges -0.308 to 0.277 (latest 0.018) — unstable.


### Target for the overnight rate

peak |ρ| = 0.02 (lags by 3 periods); no Granger causality (best p=0.1605); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet V39079 · aligned at monthly frequency · 209 overlapping observations (2009-04-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.990 | 0.990 | 0.000 | -0.36 | 1.008 |
| 3 | 0.931 | 0.931 | 0.000 | -0.63 | 1.004 |
| 6 | 0.785 | 0.785 | 0.000 | -0.50 | 1.005 |
| 12 | 0.433 | 0.433 | 0.000 | 0.05 | 1.005 |

Rolling 5-year correlation ranges -0.125 to 0.133 (latest 0.015) — unstable.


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
