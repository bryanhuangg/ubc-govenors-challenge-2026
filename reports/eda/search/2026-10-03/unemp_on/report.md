# EDA — UNEMP_ON

*Generated 2026-10-03T10:20:50 · Statistics Canada · v2063949 (table 14100287)*

> Ontario;Unemployment rate;Total - Gender;15 years and over;Estimate;Seasonally adjusted

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Target for the overnight rate, Total CPI inflation, y/y %, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 1 clear pass (Monthly real GDP by industry, y/y %), 4 marginal passes (Total CPI inflation, y/y %; CPI-trim, y/y %; Unemployment rate (SA); Target for the overnight rate).

*Why:* Passes for 5 of 5 target(s). Strongest evidence is for Monthly real GDP by industry, y/y %: it leads it by 1 month with |ρ| = 0.39, above the 0.3 floor; it beats the AR benchmark out of sample at h=[1] (best RMSE ratio 0.991, a 0.9% gain); it Granger-causes it (p = 0.0000 at lag 1). Marginal for Total CPI inflation, y/y %: the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate. Marginal for CPI-trim, y/y %: the pass rests only on an RMSE gain under 2%, so it would not survive a stricter gate. Marginal for Unemployment rate (SA): the pass rests only on Granger, so it would not survive a stricter gate. Marginal for Target for the overnight rate: the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate.

|  |  |
|---|---|
| Enter the model as | `diff` — first difference |
| Why | already expressed as a rate and I(1) in levels; the first difference is the change in percentage points, which is how the Bank discusses it |
| Series read as | percent (forced by --units percent) |
| Order of integration | I(1) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | monthly |
| History | 36.6 years (1990-01-01 → 2026-08-01, n=440) |

**Strengths**

- beats the AR benchmark for Total CPI inflation, y/y % at h=[3, 6]
- beats the AR benchmark for CPI-trim, y/y % at h=[3, 6]
- leads Monthly real GDP by industry, y/y % by 1 periods (|ρ|=0.39)
- beats the AR benchmark for Monthly real GDP by industry, y/y % at h=[1]
- beats the AR benchmark for Target for the overnight rate at h=[12]

**Red flags**

- structural break at 2008-09 financial crisis, COVID-19 shock — expect a Q&A question on this

### How this verdict was reached

A variable passes for a target when ANY of the three tests below holds. Passing at least one target gives KEEP, passing none gives WEAK, and a correlation above 0.9 with something already on the shortlist downgrades KEEP to KEEP ONE.

| Test | Passes when | Threshold set in |
|---|---|---|
| Leads the target | peak \|correlation\| >= 0.3 at a positive lead | config.LEAD_CORR |
| Beats the AR benchmark | out-of-sample RMSE ratio < 1.0 at one or more horizons | relationships.oos_gain (fixed at 1.0) |
| Granger causality | lowest p-value across the tested lags < 0.05 | relationships.granger (fixed at 0.05) |

| Target | Leads | Beats AR benchmark | Granger | Result |
|---|---|---|---|---|
| Total CPI inflation, y/y % | no — ρ=-0.20 at lead 9 | yes — best ratio 0.997 (h=[3, 6]) | yes — p=0.0205 at lag 1 | PASS (marginal) |
| CPI-trim, y/y % | no — ρ=-0.09 at lead 10 | yes — best ratio 0.997 (h=[3, 6]) | no — p=0.0782 at lag 1 | PASS (marginal) |
| Monthly real GDP by industry, y/y % | yes — ρ=-0.39 at lead 1 | yes — best ratio 0.991 (h=[1]) | yes — p=0.0000 at lag 1 | **PASS** |
| Unemployment rate (SA) | no — ρ=0.19 at lead 1 | no — best ratio 1.009 | yes — p=0.0000 at lag 1 | PASS (marginal) |
| Target for the overnight rate | no — ρ=0.15 at lead -3 | yes — best ratio 0.998 (h=[12]) | yes — p=0.0021 at lag 1 | PASS (marginal) |

Passed 5 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** Ontario unemployment rate, 15 and over, seasonally adjusted, monthly from 1976.

**Channel.** Ontario is two fifths of the economy and the home of the manufacturing sectors most exposed to US tariffs, so its slack signals both national demand and the tariff shock. Its link to national inflation runs through the same Phillips-curve channel as the national rate.

**Typical lead.** Slack feeds into core inflation over 2 to 6 quarters.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected -, observed -: matches)

- A rise in the variable is followed by a lower target 3 months later (HAC t = -2.06, p = 0.040), which is the sign theory expects: more slack weakens wage growth and pricing power.
- The correlation peaks with the variable 9 months ahead (ρ = -0.20), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.57 and 0.177 (latest -0.172) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected -, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.050 at h=3), so the data say nothing reliable about direction. Theory expects a negative sign: core inflation responds to domestic slack (the Phillips curve).
- The correlation peaks with the variable 10 months ahead (ρ = -0.09), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.167 and 0.486 (latest -0.063) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected -, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.053 at h=1), so the data say nothing reliable about direction. Theory expects a negative sign: Okun's law: rising unemployment comes with weaker output.
- The correlation peaks with the variable 1 month ahead (ρ = -0.39), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.845 and 0.294 (latest -0.23) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected +, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.121 at h=1), so the data say nothing reliable about direction. Theory expects a positive sign: Ontario is a large share of the national rate and both are persistent.
- The correlation peaks with the variable 1 month ahead (ρ = 0.19), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.344 and 0.768 (latest 0.081) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected -, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.061 at h=6), so the data say nothing reliable about direction. Theory expects a negative sign: the Bank cuts when slack opens up.
- The correlation peaks with the target 3 months ahead (ρ = 0.15): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.191 and 0.386 (latest 0.309) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (first difference), a shock fades by half in 0.4 months. That is fast: period-to-period moves are mostly noise, and the information is in the cumulated change, not the latest print.
- Its dynamics shift at 2008-09 financial crisis, COVID-19 shock (Chow test, 5%). Evidence from before the break may not describe today's economy, so lean on the post-break sample when defending the relationship.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 440 |
| Span | 1990-01-01 → 2026-08-01 |
| Frequency | monthly (median gap 31.0 days) |
| Missing periods | 0 |
| Gaps | 0 |
| Duplicate dates | 0 |
| Longest flat run | 2 |
| Last observation | 2026-08-01 (2.0 periods ago) |
| Publication lag | 34 days |

## 2. Transform choice

Transforms defined for this series: `level`, `log`, `diff`, `log_diff`, `pct`, `saar`, `yoy`, `diff2`.

Analysis below uses **`diff`** (first difference).

## 3. Stationarity and order of integration

**I(1)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.0084 | yes | 0.0172 | conflicting (ADF says stationary, KPSS disagrees) — likely trend-stationary or near-unit-root |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.086 |
| Trend strength | 0.870 |
| Seasonal dummy F-test p | 0.5106 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.201 |
| Shock half-life | 0.4 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0000 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 440 | 7.478 | 1.562 | 5.000 | 7.050 | 14.200 | 0.89 |
| pre-2020 | 360 | 7.519 | 1.499 | 5.200 | 7.050 | 11.600 | 0.74 |
| 2020-2021 | 24 | 8.979 | 2.213 | 5.200 | 9.200 | 14.200 | 0.38 |
| post-2022 | 56 | 6.571 | 0.966 | 5.000 | 6.800 | 7.900 | -0.15 |

### `diff`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 439 | 0.003 | 0.411 | -1.700 | 0.000 | 3.600 | 2.26 |
| pre-2020 | 359 | -0.001 | 0.267 | -0.900 | 0.000 | 0.900 | 0.15 |
| 2020-2021 | 24 | 0.046 | 1.326 | -1.700 | -0.200 | 3.600 | 1.25 |
| post-2022 | 56 | 0.011 | 0.375 | -1.700 | 0.000 | 1.100 | -1.18 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

8 observations (1.82%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 2020-04-01 | 3.600 | 12.14 |
| 2020-03-01 | 2.900 | 9.78 |
| 2020-05-01 | 2.100 | 7.08 |
| 2021-03-01 | -1.700 | -5.73 |
| 2022-02-01 | -1.700 | -5.73 |
| 2021-04-01 | 1.600 | 5.40 |
| 2020-06-01 | -1.600 | -5.40 |
| 2020-07-01 | -1.200 | -4.05 |

CUSUM test on recursive residuals: p = 0.5940 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 5.42 | 0.0048 | yes |
| COVID-19 shock | 8.99 | 0.0001 | yes |
| 2022 tightening cycle | 2.12 | 0.1212 | no |

**structural break indicated at: 2008-09 financial crisis, COVID-19 shock**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | 9 | -0.196 | -0.084 | 0.0205 | 0.9968 @ h=6 |
| CPI-trim, y/y % | 10 | -0.094 | 0.008 | 0.0782 | 0.9965 @ h=6 |
| Monthly real GDP by industry, y/y % | 1 | -0.390 | -0.254 | 0.0000 | 0.9912 @ h=1 |
| Unemployment rate (SA) | 1 | 0.188 | 0.118 | 0.0000 | 1.0093 @ h=1 |
| Target for the overnight rate | -3 | 0.154 | 0.076 | 0.0021 | 0.9975 @ h=12 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.20 (leads by 9 periods); Granger-causes at lag 1 (p=0.0205); beats the AR benchmark out-of-sample at h=[3, 6]; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at monthly frequency · 380 overlapping observations (1995-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.887 | 0.888 | 0.002 | -1.52 | 1.000 |
| 3 | 0.654 | 0.657 | 0.003 | -2.06 | 1.000 |
| 6 | 0.379 | 0.390 | 0.011 | -2.06 | 0.997 |
| 12 | 0.047 | 0.052 | 0.005 | -0.84 | 1.004 |

Rolling 5-year correlation ranges -0.57 to 0.177 (latest -0.172) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.09 (leads by 10 periods); no Granger causality (best p=0.0782); beats the AR benchmark out-of-sample at h=[3, 6]; relationship unstable over time

Source: Valet CPI_TRIM · aligned at monthly frequency · 380 overlapping observations (1995-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.971 | 0.971 | 0.000 | -1.48 | 1.001 |
| 3 | 0.897 | 0.898 | 0.001 | -1.96 | 0.999 |
| 6 | 0.724 | 0.728 | 0.004 | -1.68 | 0.997 |
| 12 | 0.384 | 0.392 | 0.008 | -1.27 | 1.001 |

Rolling 5-year correlation ranges -0.167 to 0.486 (latest -0.063) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.39 (leads by 1 periods); Granger-causes at lag 1 (p=0.0); beats the AR benchmark out-of-sample at h=[1]; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at monthly frequency · 343 overlapping observations (1998-01-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.774 | 0.803 | 0.029 | -1.94 | 0.991 |
| 3 | 0.321 | 0.328 | 0.007 | -1.13 | 1.009 |
| 6 | 0.126 | 0.135 | 0.010 | -1.87 | 1.002 |
| 12 | 0.027 | 0.044 | 0.016 | 1.58 | 1.008 |

Rolling 5-year correlation ranges -0.845 to 0.294 (latest -0.23) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.19 (leads by 1 periods); Granger-causes at lag 1 (p=0.0); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at monthly frequency · 439 overlapping observations (1990-02-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.950 | 0.956 | 0.005 | 1.55 | 1.009 |
| 3 | 0.793 | 0.795 | 0.002 | 1.06 | 1.019 |
| 6 | 0.655 | 0.655 | 0.000 | -0.07 | 1.013 |
| 12 | 0.453 | 0.453 | 0.000 | 0.24 | 1.010 |

Rolling 5-year correlation ranges -0.344 to 0.768 (latest 0.081) — unstable.


### Target for the overnight rate

peak |ρ| = 0.15 (lags by 3 periods); Granger-causes at lag 1 (p=0.0021); beats the AR benchmark out-of-sample at h=[12]; relationship unstable over time

Source: Valet V39079 · aligned at monthly frequency · 209 overlapping observations (2009-04-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.990 | 0.990 | 0.001 | -1.75 | 1.018 |
| 3 | 0.931 | 0.932 | 0.001 | -1.77 | 1.003 |
| 6 | 0.785 | 0.787 | 0.002 | -1.88 | 1.000 |
| 12 | 0.433 | 0.440 | 0.008 | -1.75 | 0.998 |

Rolling 5-year correlation ranges -0.191 to 0.386 (latest 0.309) — unstable.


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
