# EDA — JOB_VACANCIES

*Generated 2026-10-03T10:25:27 · Statistics Canada · v1481212145 (table 14100432)*

> Canada;Job vacancies

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Target for the overnight rate, Total CPI inflation, y/y %, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 5 clear passes (Total CPI inflation, y/y %; CPI-trim, y/y %; Monthly real GDP by industry, y/y %; Unemployment rate (SA); Target for the overnight rate).

*Why:* Passes for 5 of 5 target(s). Strongest evidence is for Total CPI inflation, y/y %: it leads it by 9 months with |ρ| = 0.67, above the 0.3 floor; it beats the AR benchmark out of sample at h=[1, 3, 6, 12] (best RMSE ratio 0.778, a 22.2% gain); it Granger-causes it (p = 0.0002 at lag 1). Also a clear pass for CPI-trim, y/y %; Monthly real GDP by industry, y/y %; Unemployment rate (SA); Target for the overnight rate.

|  |  |
|---|---|
| Enter the model as | `yoy` — % change, year over year |
| Why | I(1) in levels; y/y is stationary and is the presentation convention |
| Series read as | index or price level (forced by --units level) |
| Order of integration | I(1) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | monthly |
| History | 11.2 years (2015-04-01 → 2026-07-01, n=130) |

**Strengths**

- leads Total CPI inflation, y/y % by 9 periods (|ρ|=0.67)
- beats the AR benchmark for Total CPI inflation, y/y % at h=[1, 3, 6, 12]
- beats the AR benchmark for CPI-trim, y/y % at h=[1, 3, 6, 12]
- beats the AR benchmark for Monthly real GDP by industry, y/y % at h=[3]
- beats the AR benchmark for Unemployment rate (SA) at h=[1]
- beats the AR benchmark for Target for the overnight rate at h=[1, 3, 6, 12]

**Red flags**

- 1 gap(s) in the series
- publication lag of 85 days limits nowcasting use
- structural break at COVID-19 shock, 2022 tightening cycle — expect a Q&A question on this

### How this verdict was reached

A variable passes for a target when ANY of the three tests below holds. Passing at least one target gives KEEP, passing none gives WEAK, and a correlation above 0.9 with something already on the shortlist downgrades KEEP to KEEP ONE.

| Test | Passes when | Threshold set in |
|---|---|---|
| Leads the target | peak \|correlation\| >= 0.3 at a positive lead | config.LEAD_CORR |
| Beats the AR benchmark | out-of-sample RMSE ratio < 1.0 at one or more horizons | relationships.oos_gain (fixed at 1.0) |
| Granger causality | lowest p-value across the tested lags < 0.05 | relationships.granger (fixed at 0.05) |

| Target | Leads | Beats AR benchmark | Granger | Result |
|---|---|---|---|---|
| Total CPI inflation, y/y % | yes — ρ=0.67 at lead 9 | yes — best ratio 0.778 (h=[1, 3, 6, 12]) | yes — p=0.0002 at lag 1 | **PASS** |
| CPI-trim, y/y % | no — ρ=-0.68 at lead -12 | yes — best ratio 0.741 (h=[1, 3, 6, 12]) | yes — p=0.0000 at lag 1 | **PASS** |
| Monthly real GDP by industry, y/y % | no — ρ=0.48 at lead -2 | yes — best ratio 0.977 (h=[3]) | yes — p=0.0184 at lag 2 | **PASS** |
| Unemployment rate (SA) | no — ρ=0.78 at lead -11 | yes — best ratio 0.974 (h=[1]) | yes — p=0.0199 at lag 1 | **PASS** |
| Target for the overnight rate | no — ρ=-0.84 at lead -4 | yes — best ratio 0.730 (h=[1, 3, 6, 12]) | yes — p=0.0005 at lag 1 | **PASS** |

Passed 5 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** Number of vacant positions from the Job Vacancy and Wage Survey, seasonally adjusted, monthly from 2015. Enters as year-over-year growth.

**Channel.** Vacancies measure unmet labour demand. More vacancies per unemployed worker (the Beveridge curve) mean a tighter market and stronger wage pressure before the unemployment rate moves. The sample is short and dominated by the pandemic cycle.

**Typical lead.** Leads wages by 1 to 2 quarters and core inflation by 2 to 4.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 1 month later (HAC t = 3.79, p = 0.000), which is the sign theory expects: unmet labour demand means wage pressure and strong spending.
- The correlation peaks with the variable 9 months ahead (ρ = 0.67), so it moves early enough to help a forecast.
- The 5-year rolling correlation stays between 0.261 and 0.809 (latest 0.544), so the relationship has held across regimes.

**CPI-trim, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 1 month later (HAC t = 4.54, p = 0.000), which is the sign theory expects: a tight labour market feeds core inflation through wages.
- The correlation peaks with the target 12 months ahead (ρ = -0.68): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation moves between 0.114 and 0.75 (latest 0.364) without changing sign: the direction is stable, the strength is not.

**Monthly real GDP by industry, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 6 months later (HAC t = 3.33, p = 0.001), which is the sign theory expects: firms post vacancies when demand is strong.
- The correlation peaks with the target 2 months ahead (ρ = 0.48): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation stays between 0.429 and 0.823 (latest 0.808), so the relationship has held across regimes.

**Unemployment rate (SA)** (expected -, observed -: matches)

- A rise in the variable is followed by a lower target 3 months later (HAC t = -4.84, p = 0.000), which is the sign theory expects: the Beveridge curve: more vacancies, fewer unemployed.
- The correlation peaks with the target 11 months ahead (ρ = 0.78): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.065 and 0.228 (latest -0.038) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 12 months later (HAC t = 4.62, p = 0.000), which is the sign theory expects: the Bank tightens into a tight labour market.
- The correlation peaks with the target 4 months ahead (ρ = -0.84): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation moves between -0.911 and -0.253 (latest -0.901) without changing sign: the direction is stable, the strength is not.

### What the diagnostics mean

- In the form it enters the model (% change, year over year), a shock fades by half in 13 months (about 1.1 years). That is slow-moving: a shock today still matters well into a 3-year projection, and a VAR will need enough lags to carry it.
- Its dynamics shift at COVID-19 shock, 2022 tightening cycle (Chow test, 5%). Evidence from before the break may not describe today's economy, so lean on the post-break sample when defending the relationship.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 130 |
| Span | 2015-04-01 → 2026-07-01 |
| Frequency | monthly (median gap 31.0 days) |
| Missing periods | 4 |
| Gaps | 1 |
| Duplicate dates | 0 |
| Longest flat run | 0 |
| Last observation | 2026-07-01 (3.0 periods ago) |
| Publication lag | 85 days |

Gaps found:

| After | Before | Days | Missing periods |
|---|---|---|---|
| 2020-03-01 | 2020-10-01 | 214 | 6 |

## 2. Transform choice

Transforms defined for this series: `level`, `log`, `diff`, `log_diff`, `pct`, `saar`, `yoy`, `diff2`.

Analysis below uses **`yoy`** (% change, year over year).

## 3. Stationarity and order of integration

**I(1)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.2803 | no | 0.0142 | non-stationary (both tests agree) |
| `diff` | 0.0015 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.000 |
| Trend strength | 0.955 |
| Seasonal dummy F-test p | 0.9846 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.948 |
| Shock half-life | 13.0 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0000 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 130 | 578,486.462 | 174,958.614 | 339,295.000 | 533,207.500 | 990,325.000 | 0.99 |
| pre-2020 | 57 | 455,913.246 | 72,260.102 | 339,295.000 | 439,825.000 | 574,865.000 | 0.01 |
| 2020-2021 | 18 | 708,285.278 | 159,457.943 | 527,265.000 | 638,980.000 | 976,955.000 | 0.55 |
| post-2022 | 55 | 663,037.273 | 175,924.585 | 481,405.000 | 587,295.000 | 990,325.000 | 0.65 |

### `yoy`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 118 | 5.180 | 23.565 | -30.322 | 2.520 | 78.487 | 0.87 |
| pre-2020 | 45 | 10.294 | 11.643 | -22.642 | 11.812 | 30.797 | -0.66 |
| 2020-2021 | 18 | 28.888 | 26.629 | -3.569 | 19.475 | 78.487 | 0.53 |
| post-2022 | 55 | -6.763 | 22.695 | -30.322 | -12.639 | 64.388 | 1.77 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

0 observations (0.00%) exceed a robust z-score of 4.0 using median/MAD.

CUSUM test on recursive residuals: p = 0.0284 (break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | not enough observations on one side of the break |  |  |
| COVID-19 shock | 3.23 | 0.0434 | yes |
| 2022 tightening cycle | 4.50 | 0.0131 | yes |

**structural break indicated at: COVID-19 shock, 2022 tightening cycle**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | 9 | 0.669 | 0.286 | 0.0002 | 0.7782 @ h=6 |
| CPI-trim, y/y % | -12 | -0.683 | 0.040 | 0.0000 | 0.7409 @ h=6 |
| Monthly real GDP by industry, y/y % | -2 | 0.481 | 0.477 | 0.0184 | 0.9768 @ h=3 |
| Unemployment rate (SA) | -11 | 0.783 | 0.047 | 0.0199 | 0.9738 @ h=1 |
| Target for the overnight rate | -4 | -0.836 | -0.754 | 0.0005 | 0.7301 @ h=12 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.67 (leads by 9 periods); Granger-causes at lag 1 (p=0.0002); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship stable

Source: Valet STATIC_TOTALCPICHANGE · aligned at monthly frequency · 118 overlapping observations (2016-04-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.933 | 0.941 | 0.007 | 3.79 | 0.932 |
| 3 | 0.753 | 0.808 | 0.055 | 3.97 | 0.860 |
| 6 | 0.491 | 0.681 | 0.190 | 3.98 | 0.778 |
| 12 | 0.127 | 0.358 | 0.231 | 2.58 | 0.864 |

Rolling 5-year correlation ranges 0.261 to 0.809 (latest 0.544) — stable.


### CPI-trim, y/y %

peak |ρ| = 0.68 (lags by 12 periods); Granger-causes at lag 1 (p=0.0); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: Valet CPI_TRIM · aligned at monthly frequency · 118 overlapping observations (2016-04-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.976 | 0.981 | 0.005 | 4.54 | 0.885 |
| 3 | 0.883 | 0.926 | 0.043 | 4.52 | 0.783 |
| 6 | 0.662 | 0.806 | 0.144 | 3.95 | 0.741 |
| 12 | 0.280 | 0.482 | 0.202 | 2.63 | 0.853 |

Rolling 5-year correlation ranges 0.114 to 0.75 (latest 0.364) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.48 (lags by 2 periods); Granger-causes at lag 2 (p=0.0184); beats the AR benchmark out-of-sample at h=[3]; relationship stable

Source: StatCan v65201210 (36-10-0434-01) · aligned at monthly frequency · 118 overlapping observations (2016-04-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.583 | 0.587 | 0.003 | 0.99 | 1.014 |
| 3 | 0.066 | 0.123 | 0.057 | 2.73 | 0.977 |
| 6 | 0.008 | 0.113 | 0.105 | 3.33 | 1.079 |
| 12 | 0.009 | 0.032 | 0.022 | 1.76 | 1.184 |

Rolling 5-year correlation ranges 0.429 to 0.823 (latest 0.808) — stable.


### Unemployment rate (SA)

peak |ρ| = 0.78 (lags by 11 periods); Granger-causes at lag 1 (p=0.0199); beats the AR benchmark out-of-sample at h=[1]; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at monthly frequency · 118 overlapping observations (2016-04-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.721 | 0.727 | 0.007 | -2.91 | 0.974 |
| 3 | 0.255 | 0.281 | 0.026 | -4.84 | 1.043 |
| 6 | 0.058 | 0.154 | 0.096 | -4.04 | 1.469 |
| 12 | 0.022 | 0.128 | 0.106 | -3.85 | 1.226 |

Rolling 5-year correlation ranges -0.065 to 0.228 (latest -0.038) — unstable.


### Target for the overnight rate

peak |ρ| = 0.84 (lags by 4 periods); Granger-causes at lag 1 (p=0.0005); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: Valet V39079 · aligned at monthly frequency · 118 overlapping observations (2016-04-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.987 | 0.989 | 0.001 | 2.66 | 0.946 |
| 3 | 0.913 | 0.926 | 0.013 | 2.27 | 0.928 |
| 6 | 0.729 | 0.806 | 0.077 | 2.63 | 0.875 |
| 12 | 0.307 | 0.649 | 0.341 | 4.62 | 0.730 |

Rolling 5-year correlation ranges -0.911 to -0.253 (latest -0.901) — unstable.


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
