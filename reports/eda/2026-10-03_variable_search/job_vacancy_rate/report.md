# EDA — JOB_VACANCY_RATE

*Generated 2026-10-03T10:25:37 · Statistics Canada · v1481212147 (table 14100432)*

> Canada;Job vacancy rate

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Target for the overnight rate, Total CPI inflation, y/y %**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 3 clear passes (Total CPI inflation, y/y %; CPI-trim, y/y %; Target for the overnight rate), 1 marginal pass (Monthly real GDP by industry, y/y %), 1 fail (Unemployment rate (SA)).

*Why:* Passes for 4 of 5 target(s). Strongest evidence is for Target for the overnight rate: it leads it by 3 months with |ρ| = 0.35, above the 0.3 floor; it Granger-causes it (p = 0.0128 at lag 11). Also a clear pass for Total CPI inflation, y/y %; CPI-trim, y/y %. Marginal for Monthly real GDP by industry, y/y %: the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate. Fails all three tests for Unemployment rate (SA).

|  |  |
|---|---|
| Enter the model as | `diff` — first difference |
| Why | already expressed as a rate and I(1) in levels; the first difference is the change in percentage points, which is how the Bank discusses it |
| Series read as | percent (forced by --units percent) |
| Order of integration | I(1) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | monthly |
| History | 11.2 years (2015-04-01 → 2026-07-01, n=130) |

**Strengths**

- beats the AR benchmark for Total CPI inflation, y/y % at h=[1, 6, 12]
- beats the AR benchmark for CPI-trim, y/y % at h=[1, 3, 6, 12]
- beats the AR benchmark for Monthly real GDP by industry, y/y % at h=[1, 12]
- leads Target for the overnight rate by 3 periods (|ρ|=0.35)

**Red flags**

- 1 gap(s) in the series
- publication lag of 85 days limits nowcasting use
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
| Total CPI inflation, y/y % | no — ρ=-0.36 at lead -8 | yes — best ratio 0.959 (h=[1, 6, 12]) | yes — p=0.0100 at lag 9 | **PASS** |
| CPI-trim, y/y % | no — ρ=-0.34 at lead -8 | yes — best ratio 0.949 (h=[1, 3, 6, 12]) | yes — p=0.0069 at lag 10 | **PASS** |
| Monthly real GDP by industry, y/y % | no — ρ=-0.30 at lead -9 | yes — best ratio 0.997 (h=[1, 12]) | yes — p=0.0125 at lag 9 | PASS (marginal) |
| Unemployment rate (SA) | no — ρ=0.39 at lead -5 | no — best ratio 1.003 | no — p=0.2015 at lag 4 | fail |
| Target for the overnight rate | yes — ρ=-0.35 at lead 3 | no — best ratio 1.003 | yes — p=0.0128 at lag 11 | **PASS** |

Passed 4 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** Vacancies as a share of vacancies plus payroll employment, seasonally adjusted, monthly from 2015.

**Channel.** The vacancy rate scales unmet labour demand by the size of the labour market. It is the tightness measure in Beveridge-curve work and leads wage growth. Short sample.

**Typical lead.** Leads wages by 1 to 2 quarters and core inflation by 2 to 4.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 6 months later (HAC t = 3.10, p = 0.002), which is the sign theory expects: unmet labour demand means wage pressure and strong spending.
- The correlation peaks with the target 8 months ahead (ρ = -0.36): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.176 and 0.289 (latest -0.062) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 6 months later (HAC t = 2.72, p = 0.007), which is the sign theory expects: a tight labour market feeds core inflation through wages.
- The correlation peaks with the target 8 months ahead (ρ = -0.34): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.261 and 0.35 (latest -0.138) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 12 months later (HAC t = 2.02, p = 0.044), which is the sign theory expects: firms post vacancies when demand is strong.
- The correlation peaks with the target 9 months ahead (ρ = -0.30): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.025 and 0.357 (latest 0.166) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected -, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.222 at h=12), so the data say nothing reliable about direction. Theory expects a negative sign: the Beveridge curve: a higher vacancy rate, lower unemployment.
- The correlation peaks with the target 5 months ahead (ρ = 0.39): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation stays between 0.006 and 0.434 (latest 0.237), so the relationship has held across regimes.

**Target for the overnight rate** (expected +, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.151 at h=6), so the data say nothing reliable about direction. Theory expects a positive sign: the Bank tightens into a tight labour market.
- The correlation peaks with the variable 3 months ahead (ρ = -0.35), so it moves early enough to help a forecast.
- The 5-year rolling correlation stays between -0.465 and -0.068 (latest -0.351), so the relationship has held across regimes.

### What the diagnostics mean

- In the form it enters the model (first difference), a shock fades by half in 0.3 months. That is fast: period-to-period moves are mostly noise, and the information is in the cumulated change, not the latest print.
- Its dynamics shift at 2022 tightening cycle (Chow test, 5%). Evidence from before the break may not describe today's economy, so lean on the post-break sample when defending the relationship.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 130 |
| Span | 2015-04-01 → 2026-07-01 |
| Frequency | monthly (median gap 31.0 days) |
| Missing periods | 4 |
| Gaps | 1 |
| Duplicate dates | 0 |
| Longest flat run | 7 |
| Last observation | 2026-07-01 (3.0 periods ago) |
| Publication lag | 85 days |

Gaps found:

| After | Before | Days | Missing periods |
|---|---|---|---|
| 2020-03-01 | 2020-10-01 | 214 | 6 |

## 2. Transform choice

Transforms defined for this series: `level`, `log`, `diff`, `log_diff`, `pct`, `saar`, `yoy`, `diff2`.

Analysis below uses **`diff`** (first difference).

## 3. Stationarity and order of integration

**I(1)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.3182 | no | 0.0310 | non-stationary (both tests agree) |
| `diff` | 0.0162 | yes | 0.0699 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.000 |
| Trend strength | 0.948 |
| Seasonal dummy F-test p | 0.9835 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | -0.077 |
| Shock half-life | 0.3 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0003 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 130 | 3.418 | 0.953 | 2.200 | 3.100 | 5.700 | 1.10 |
| pre-2020 | 57 | 2.832 | 0.375 | 2.200 | 2.800 | 3.500 | -0.08 |
| 2020-2021 | 18 | 4.306 | 0.883 | 3.100 | 4.000 | 5.700 | 0.37 |
| post-2022 | 55 | 3.735 | 1.024 | 2.700 | 3.300 | 5.700 | 0.69 |

### `diff`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 129 | 0.000 | 0.162 | -0.400 | 0.000 | 0.700 | 1.11 |
| pre-2020 | 56 | 0.005 | 0.110 | -0.300 | 0.000 | 0.200 | -0.19 |
| 2020-2021 | 18 | 0.144 | 0.275 | -0.300 | 0.100 | 0.700 | 0.38 |
| post-2022 | 55 | -0.053 | 0.127 | -0.400 | 0.000 | 0.400 | 0.09 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

2 observations (1.55%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 2021-06-01 | 0.700 | 4.72 |
| 2020-10-01 | 0.600 | 4.05 |

CUSUM test on recursive residuals: p = 0.0048 (break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | not enough observations on one side of the break |  |  |
| COVID-19 shock | 0.87 | 0.4207 | no |
| 2022 tightening cycle | 5.47 | 0.0053 | yes |

**structural break indicated at: 2022 tightening cycle**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | -8 | -0.355 | -0.103 | 0.0100 | 0.9589 @ h=12 |
| CPI-trim, y/y % | -8 | -0.345 | -0.168 | 0.0069 | 0.9492 @ h=12 |
| Monthly real GDP by industry, y/y % | -9 | -0.296 | 0.134 | 0.0125 | 0.9968 @ h=1 |
| Unemployment rate (SA) | -5 | 0.391 | 0.244 | 0.2015 | 1.0029 @ h=1 |
| Target for the overnight rate | 3 | -0.348 | -0.331 | 0.0128 | 1.0033 @ h=3 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.36 (lags by 8 periods); Granger-causes at lag 9 (p=0.01); beats the AR benchmark out-of-sample at h=[1, 6, 12]; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at monthly frequency · 129 overlapping observations (2015-05-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.935 | 0.937 | 0.003 | 2.27 | 0.991 |
| 3 | 0.763 | 0.771 | 0.008 | 1.81 | 1.000 |
| 6 | 0.512 | 0.549 | 0.037 | 3.10 | 0.977 |
| 12 | 0.153 | 0.247 | 0.094 | 2.25 | 0.959 |

Rolling 5-year correlation ranges -0.176 to 0.289 (latest -0.062) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.34 (lags by 8 periods); Granger-causes at lag 10 (p=0.0069); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: Valet CPI_TRIM · aligned at monthly frequency · 129 overlapping observations (2015-05-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.977 | 0.978 | 0.001 | 2.18 | 0.988 |
| 3 | 0.889 | 0.895 | 0.005 | 2.49 | 0.983 |
| 6 | 0.679 | 0.703 | 0.024 | 2.72 | 0.972 |
| 12 | 0.314 | 0.396 | 0.083 | 2.56 | 0.949 |

Rolling 5-year correlation ranges -0.261 to 0.35 (latest -0.138) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.30 (lags by 9 periods); Granger-causes at lag 9 (p=0.0125); beats the AR benchmark out-of-sample at h=[1, 12]; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at monthly frequency · 129 overlapping observations (2015-05-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.596 | 0.610 | 0.014 | 1.46 | 0.997 |
| 3 | 0.080 | 0.081 | 0.001 | 0.31 | 1.029 |
| 6 | 0.014 | 0.069 | 0.055 | 1.80 | 1.020 |
| 12 | 0.010 | 0.024 | 0.014 | 2.02 | 0.997 |

Rolling 5-year correlation ranges -0.025 to 0.357 (latest 0.166) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.39 (lags by 5 periods); no Granger causality (best p=0.2015); does not beat the AR benchmark out-of-sample; relationship stable

Source: StatCan v2062815 (14-10-0287-01) · aligned at monthly frequency · 129 overlapping observations (2015-05-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.731 | 0.741 | 0.010 | -1.02 | 1.003 |
| 3 | 0.270 | 0.271 | 0.000 | 0.19 | 1.029 |
| 6 | 0.069 | 0.071 | 0.002 | -0.67 | 1.013 |
| 12 | 0.015 | 0.021 | 0.006 | -1.22 | 1.015 |

Rolling 5-year correlation ranges 0.006 to 0.434 (latest 0.237) — stable.


### Target for the overnight rate

peak |ρ| = 0.35 (leads by 3 periods); Granger-causes at lag 11 (p=0.0128); does not beat the AR benchmark out-of-sample; relationship stable

Source: Valet V39079 · aligned at monthly frequency · 129 overlapping observations (2015-05-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.988 | 0.988 | 0.000 | -0.03 | 1.013 |
| 3 | 0.919 | 0.920 | 0.001 | -1.43 | 1.003 |
| 6 | 0.748 | 0.750 | 0.002 | -1.44 | 1.004 |
| 12 | 0.349 | 0.349 | 0.001 | -0.44 | 1.010 |

Rolling 5-year correlation ranges -0.465 to -0.068 (latest -0.351) — stable.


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
