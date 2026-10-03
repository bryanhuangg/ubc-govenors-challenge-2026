# EDA — NHPI

*Generated 2026-10-03T10:19:28 · Statistics Canada · v111955442 (table 18100205)*

> Canada;Total (house and land)

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Target for the overnight rate, Total CPI inflation, y/y %, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 4 clear passes (Total CPI inflation, y/y %; CPI-trim, y/y %; Unemployment rate (SA); Target for the overnight rate), 1 marginal pass (Monthly real GDP by industry, y/y %).

*Why:* Passes for 5 of 5 target(s). Strongest evidence is for CPI-trim, y/y %: it leads it by 11 months with |ρ| = 0.60, above the 0.3 floor; it beats the AR benchmark out of sample at h=[1, 3, 6, 12] (best RMSE ratio 0.828, a 17.2% gain); it Granger-causes it (p = 0.0000 at lag 1). Also a clear pass for Total CPI inflation, y/y %; Unemployment rate (SA); Target for the overnight rate. Marginal for Monthly real GDP by industry, y/y %: the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate.

|  |  |
|---|---|
| Enter the model as | `yoy` — % change, year over year |
| Why | I(1) in levels; y/y is stationary and is the presentation convention |
| Series read as | index or price level (forced by --units index) |
| Order of integration | I(1) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | monthly |
| History | 36.6 years (1990-01-01 → 2026-08-01, n=440) |

**Strengths**

- leads Total CPI inflation, y/y % by 8 periods (|ρ|=0.51)
- beats the AR benchmark for Total CPI inflation, y/y % at h=[1, 3, 6, 12]
- leads CPI-trim, y/y % by 11 periods (|ρ|=0.60)
- beats the AR benchmark for CPI-trim, y/y % at h=[1, 3, 6, 12]
- beats the AR benchmark for Monthly real GDP by industry, y/y % at h=[3, 6]
- leads Unemployment rate (SA) by 12 periods (|ρ|=0.61)
- beats the AR benchmark for Unemployment rate (SA) at h=[1, 3, 6, 12]
- beats the AR benchmark for Target for the overnight rate at h=[1, 3, 6, 12]

**Red flags**

- 4.0% of observations are outliers
- structural break at 2022 tightening cycle — expect a Q&A question on this

### How this verdict was reached

A variable passes for a target when ANY of the three tests below holds. Passing at least one target gives KEEP, passing none gives WEAK, and a correlation above 0.9 with something already on the shortlist downgrades KEEP to KEEP ONE.

| Test | Passes when | Threshold set in |
|---|---|---|
| Leads the target | peak \|correlation\| >= 0.3 at a positive lead | config.LEAD_CORR |
| Beats the AR benchmark | out-of-sample RMSE ratio < 1.0 at one or more horizons | relationships.oos_gain (fixed at 1.0) |
| Granger causality | lowest p-value across the tested lags < 0.05 | relationships.granger (fixed at 0.05) |

| Target | Leads | Beats AR benchmark | Granger | Result |
|---|---|---|---|---|
| Total CPI inflation, y/y % | yes — ρ=0.51 at lead 8 | yes — best ratio 0.906 (h=[1, 3, 6, 12]) | yes — p=0.0020 at lag 1 | **PASS** |
| CPI-trim, y/y % | yes — ρ=0.60 at lead 11 | yes — best ratio 0.828 (h=[1, 3, 6, 12]) | yes — p=0.0000 at lag 1 | **PASS** |
| Monthly real GDP by industry, y/y % | no — ρ=0.37 at lead 0 | yes — best ratio 0.992 (h=[3, 6]) | yes — p=0.0020 at lag 5 | PASS (marginal) |
| Unemployment rate (SA) | yes — ρ=-0.61 at lead 12 | yes — best ratio 0.880 (h=[1, 3, 6, 12]) | yes — p=0.0007 at lag 1 | **PASS** |
| Target for the overnight rate | no — ρ=-0.58 at lead -9 | yes — best ratio 0.725 (h=[1, 3, 6, 12]) | yes — p=0.0000 at lag 1 | **PASS** |

Passed 5 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** Builders' selling prices of new houses, total of house and land, Canada, monthly from 1981. Enters as year-over-year growth.

**Channel.** New-house prices track construction costs and housing demand. They feed CPI directly through the replacement-cost part of owned accommodation, which is a sizeable core component, and indirectly through housing wealth and residential investment.

**Typical lead.** Replacement cost enters CPI within 1 to 2 quarters; the demand channel takes 2 to 4 quarters.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 3 months later (HAC t = 2.89, p = 0.004), which is the sign theory expects: owned-accommodation replacement cost in the CPI is built from this index, and higher house prices signal strong demand.
- The correlation peaks with the variable 8 months ahead (ρ = 0.51), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.406 and 0.751 (latest 0.751) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 1 month later (HAC t = 5.79, p = 0.000), which is the sign theory expects: replacement cost is a core component, and housing demand tightens capacity.
- The correlation peaks with the variable 11 months ahead (ρ = 0.60), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.778 and 0.883 (latest 0.675) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected +, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.085 at h=3), so the data say nothing reliable about direction. Theory expects a positive sign: rising new-house prices come with strong residential investment and a wealth effect on consumption.
- The correlation peaks in the same period (ρ = 0.37): the variable moves with the target, which helps nowcast it more than forecast it.
- The 5-year rolling correlation swings between -0.594 and 0.942 (latest 0.932) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected -, observed -: matches)

- A rise in the variable is followed by a lower target 1 month later (HAC t = -3.98, p = 0.000), which is the sign theory expects: a housing boom employs construction and related services.
- The correlation peaks with the variable 12 months ahead (ρ = -0.61), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.827 and 0.844 (latest -0.388) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 12 months later (HAC t = 3.26, p = 0.001), which is the sign theory expects: the Bank leans against housing-led demand and the inflation it brings.
- The correlation peaks with the target 9 months ahead (ρ = -0.58): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.844 and 0.71 (latest -0.645) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (% change, year over year), a shock fades by half in 37.4 months (about 3.1 years). That is slow-moving: a shock today still matters well into a 3-year projection, and a VAR will need enough lags to carry it.
- Its dynamics shift at 2022 tightening cycle (Chow test, 5%). Evidence from before the break may not describe today's economy, so lean on the post-break sample when defending the relationship.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 440 |
| Span | 1990-01-01 → 2026-08-01 |
| Frequency | monthly (median gap 31.0 days) |
| Missing periods | 0 |
| Gaps | 0 |
| Duplicate dates | 0 |
| Longest flat run | 5 |
| Last observation | 2026-08-01 (2.0 periods ago) |
| Publication lag | 47 days |

## 2. Transform choice

Transforms defined for this series: `level`, `log`, `diff`, `log_diff`, `pct`, `saar`, `yoy`, `diff2`.

Analysis below uses **`yoy`** (% change, year over year).

## 3. Stationarity and order of integration

**I(1)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.9386 | no | 0.0100 | non-stationary (both tests agree) |
| `diff` | 0.0007 | yes | 0.0832 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.005 |
| Trend strength | 0.999 |
| Seasonal dummy F-test p | 0.7018 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.982 |
| Shock half-life | 37.4 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0000 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 440 | 83.180 | 23.853 | 55.000 | 86.350 | 126.100 | 0.32 |
| pre-2020 | 360 | 74.994 | 17.753 | 55.000 | 70.000 | 103.400 | 0.25 |
| 2020-2021 | 24 | 110.742 | 6.248 | 103.400 | 108.600 | 120.800 | 0.32 |
| post-2022 | 56 | 123.986 | 1.568 | 120.400 | 124.500 | 126.100 | -0.91 |

### `yoy`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 428 | 2.046 | 3.525 | -9.709 | 1.600 | 12.167 | 0.44 |
| pre-2020 | 348 | 1.922 | 3.185 | -9.709 | 1.704 | 12.033 | -0.07 |
| 2020-2021 | 24 | 6.191 | 4.611 | 0.194 | 5.029 | 12.167 | 0.11 |
| post-2022 | 56 | 1.036 | 3.862 | -2.425 | -0.320 | 11.835 | 1.50 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

17 observations (3.97%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 1991-02-01 | -9.709 | -4.77 |
| 1991-04-01 | -9.709 | -4.77 |
| 1991-03-01 | -9.532 | -4.69 |
| 2021-08-01 | 12.167 | 4.45 |
| 2006-08-01 | 12.033 | 4.40 |
| 2006-09-01 | 11.967 | 4.37 |
| 2021-07-01 | 11.939 | 4.36 |
| 2021-06-01 | 11.889 | 4.34 |
| 2022-01-01 | 11.835 | 4.31 |
| 1991-05-01 | -8.618 | -4.31 |
| 2021-11-01 | 11.677 | 4.25 |
| 2021-12-01 | 11.645 | 4.23 |

CUSUM test on recursive residuals: p = 0.0041 (break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 2.29 | 0.1026 | no |
| COVID-19 shock | 1.27 | 0.2816 | no |
| 2022 tightening cycle | 20.88 | 0.0000 | yes |

**structural break indicated at: 2022 tightening cycle**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | 8 | 0.514 | 0.347 | 0.0020 | 0.9061 @ h=12 |
| CPI-trim, y/y % | 11 | 0.598 | 0.285 | 0.0000 | 0.828 @ h=6 |
| Monthly real GDP by industry, y/y % | 0 | 0.367 | 0.367 | 0.0020 | 0.9924 @ h=3 |
| Unemployment rate (SA) | 12 | -0.611 | -0.395 | 0.0007 | 0.8796 @ h=12 |
| Target for the overnight rate | -9 | -0.579 | -0.385 | 0.0000 | 0.7248 @ h=12 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.51 (leads by 8 periods); Granger-causes at lag 1 (p=0.002); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at monthly frequency · 380 overlapping observations (1995-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.887 | 0.889 | 0.003 | 2.56 | 0.995 |
| 3 | 0.654 | 0.681 | 0.027 | 2.89 | 0.967 |
| 6 | 0.379 | 0.468 | 0.089 | 2.71 | 0.933 |
| 12 | 0.047 | 0.229 | 0.182 | 2.10 | 0.906 |

Rolling 5-year correlation ranges -0.406 to 0.751 (latest 0.751) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.60 (leads by 11 periods); Granger-causes at lag 1 (p=0.0); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: Valet CPI_TRIM · aligned at monthly frequency · 380 overlapping observations (1995-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.971 | 0.974 | 0.003 | 5.79 | 0.945 |
| 3 | 0.897 | 0.922 | 0.025 | 4.99 | 0.864 |
| 6 | 0.724 | 0.808 | 0.085 | 4.03 | 0.828 |
| 12 | 0.384 | 0.561 | 0.177 | 2.73 | 0.844 |

Rolling 5-year correlation ranges -0.778 to 0.883 (latest 0.675) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.37 (moves contemporaneously with periods); Granger-causes at lag 5 (p=0.002); beats the AR benchmark out-of-sample at h=[3, 6]; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at monthly frequency · 343 overlapping observations (1998-01-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.774 | 0.776 | 0.002 | 1.35 | 1.001 |
| 3 | 0.321 | 0.341 | 0.020 | 1.72 | 0.992 |
| 6 | 0.126 | 0.152 | 0.027 | 1.58 | 0.999 |
| 12 | 0.027 | 0.051 | 0.024 | 0.97 | 1.018 |

Rolling 5-year correlation ranges -0.594 to 0.942 (latest 0.932) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.61 (leads by 12 periods); Granger-causes at lag 1 (p=0.0007); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at monthly frequency · 428 overlapping observations (1991-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.951 | 0.952 | 0.001 | -3.98 | 0.987 |
| 3 | 0.796 | 0.810 | 0.014 | -3.43 | 0.967 |
| 6 | 0.666 | 0.712 | 0.046 | -3.42 | 0.930 |
| 12 | 0.473 | 0.596 | 0.124 | -3.88 | 0.880 |

Rolling 5-year correlation ranges -0.827 to 0.844 (latest -0.388) — unstable.


### Target for the overnight rate

peak |ρ| = 0.58 (lags by 9 periods); Granger-causes at lag 1 (p=0.0); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: Valet V39079 · aligned at monthly frequency · 209 overlapping observations (2009-04-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.990 | 0.991 | 0.001 | 2.78 | 0.953 |
| 3 | 0.931 | 0.942 | 0.011 | 2.18 | 0.930 |
| 6 | 0.785 | 0.839 | 0.054 | 2.10 | 0.882 |
| 12 | 0.433 | 0.709 | 0.277 | 3.26 | 0.725 |

Rolling 5-year correlation ranges -0.844 to 0.71 (latest -0.645) — unstable.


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
