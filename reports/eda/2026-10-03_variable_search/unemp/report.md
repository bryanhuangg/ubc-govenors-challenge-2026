# EDA — UNEMP

*Generated 2026-10-03T10:20:31 · Statistics Canada · v2062815 (table 14100287)*

> Canada;Unemployment rate;Total - Gender;15 years and over;Estimate;Seasonally adjusted

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Target for the overnight rate, Total CPI inflation, y/y %, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 1 clear pass (Monthly real GDP by industry, y/y %), 4 marginal passes (Total CPI inflation, y/y %; CPI-trim, y/y %; Unemployment rate (SA); Target for the overnight rate).

*Why:* Passes for 5 of 5 target(s). Strongest evidence is for Monthly real GDP by industry, y/y %: it leads it by 1 month with |ρ| = 0.40, above the 0.3 floor; it Granger-causes it (p = 0.0000 at lag 1). Marginal for Total CPI inflation, y/y %: the pass rests only on Granger, so it would not survive a stricter gate. Marginal for CPI-trim, y/y %: the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate. Marginal for Unemployment rate (SA): the pass rests only on Granger, so it would not survive a stricter gate. Marginal for Target for the overnight rate: the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate.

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

- beats the AR benchmark for CPI-trim, y/y % at h=[1, 3, 6, 12]
- leads Monthly real GDP by industry, y/y % by 1 periods (|ρ|=0.40)
- beats the AR benchmark for Target for the overnight rate at h=[12]

**Red flags**

- 3.0% of observations are outliers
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
| Total CPI inflation, y/y % | no — ρ=-0.20 at lead 9 | no — best ratio 1.002 | yes — p=0.0238 at lag 1 | PASS (marginal) |
| CPI-trim, y/y % | no — ρ=-0.10 at lead 10 | yes — best ratio 0.994 (h=[1, 3, 6, 12]) | yes — p=0.0205 at lag 1 | PASS (marginal) |
| Monthly real GDP by industry, y/y % | yes — ρ=-0.40 at lead 1 | no — best ratio 1.014 | yes — p=0.0000 at lag 1 | **PASS** |
| Unemployment rate (SA) | no — ρ=0.20 at lead 1 | no — best ratio 1.016 | yes — p=0.0000 at lag 1 | PASS (marginal) |
| Target for the overnight rate | no — ρ=0.15 at lead -2 | yes — best ratio 0.998 (h=[12]) | yes — p=0.0060 at lag 1 | PASS (marginal) |

Passed 5 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** Unemployment rate, 15 years and over, seasonally adjusted, from the Labour Force Survey. Monthly, released about five weeks after the reference month.

**Channel.** The main gauge of labour-market slack. Higher unemployment means less wage pressure and weaker spending: the Phillips-curve channel through which slack lowers inflation.

**Typical lead.** Slack feeds into core inflation over roughly 2 to 6 quarters; policy responds within a couple of decisions.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected -, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.054 at h=1), so the data say nothing reliable about direction. Theory expects a negative sign: more slack weakens wage growth and pricing power, lowering inflation (the Phillips curve).
- The correlation peaks with the variable 9 months ahead (ρ = -0.20), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.497 and 0.232 (latest -0.226) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected -, observed -: matches)

- A rise in the variable is followed by a lower target 1 month later (HAC t = -2.96, p = 0.003), which is the sign theory expects: core inflation responds to domestic slack more cleanly than headline (the Phillips curve).
- The correlation peaks with the variable 10 months ahead (ρ = -0.10), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.142 and 0.564 (latest -0.105) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected -, observed +: contradicts)

- A rise in the variable is followed by a higher target 12 months later (HAC t = 2.21, p = 0.027). **Counter-intuitive:** theory expects a negative sign (Okun's law: rising unemployment comes with weaker output growth). The usual explanation: unemployment lags the cycle, so after a recession it keeps rising while growth has already rebounded, which can flip the sign at longer horizons. Expect a Q&A question on this.
- The correlation peaks with the variable 1 month ahead (ρ = -0.40), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.914 and 0.375 (latest -0.364) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 1 month later (HAC t = 2.13, p = 0.033), which is the sign theory expects: unemployment is persistent, since job losses take time to reverse (hysteresis).
- The correlation peaks with the variable 1 month ahead (ρ = 0.20), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.556 and 0.835 (latest 0.108) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected -, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.055 at h=3), so the data say nothing reliable about direction. Theory expects a negative sign: the Bank cuts when slack opens up.
- The correlation peaks with the target 2 months ahead (ρ = 0.15): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.225 and 0.504 (latest 0.43) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (first difference), a shock fades by half in 0.7 months. That is fast: period-to-period moves are mostly noise, and the information is in the cumulated change, not the latest print.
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
| Longest flat run | 4 |
| Last observation | 2026-08-01 (2.0 periods ago) |
| Publication lag | 34 days |

## 2. Transform choice

Transforms defined for this series: `level`, `log`, `diff`, `log_diff`, `pct`, `saar`, `yoy`, `diff2`.

Analysis below uses **`diff`** (first difference).

## 3. Stationarity and order of integration

**I(1)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.0699 | no | 0.0100 | non-stationary (both tests agree) |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.000 |
| Trend strength | 0.877 |
| Seasonal dummy F-test p | 0.4736 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.371 |
| Shock half-life | 0.7 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0000 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 440 | 7.665 | 1.638 | 4.800 | 7.300 | 14.200 | 0.97 |
| pre-2020 | 360 | 7.853 | 1.534 | 5.500 | 7.400 | 12.100 | 0.86 |
| 2020-2021 | 24 | 8.613 | 2.331 | 5.500 | 8.400 | 14.200 | 0.97 |
| post-2022 | 56 | 6.055 | 0.724 | 4.800 | 6.350 | 7.100 | -0.21 |

### `diff`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 439 | -0.003 | 0.368 | -1.700 | 0.000 | 5.200 | 6.89 |
| pre-2020 | 359 | -0.006 | 0.185 | -0.500 | 0.000 | 0.700 | 0.54 |
| 2020-2021 | 24 | 0.013 | 1.390 | -1.700 | -0.250 | 5.200 | 2.43 |
| post-2022 | 56 | 0.009 | 0.214 | -0.900 | 0.000 | 0.500 | -1.15 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

13 observations (2.96%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 2020-04-01 | 5.200 | 35.07 |
| 2020-03-01 | 2.700 | 18.21 |
| 2020-07-01 | -1.700 | -11.47 |
| 2020-06-01 | -1.600 | -10.79 |
| 2020-09-01 | -1.000 | -6.74 |
| 2022-02-01 | -0.900 | -6.07 |
| 2020-08-01 | -0.800 | -5.40 |
| 2021-03-01 | -0.800 | -5.40 |
| 1992-11-01 | 0.700 | 4.72 |
| 2021-02-01 | -0.700 | -4.72 |
| 1996-06-01 | 0.600 | 4.05 |
| 2009-02-01 | 0.600 | 4.05 |

CUSUM test on recursive residuals: p = 0.4026 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 7.07 | 0.0010 | yes |
| COVID-19 shock | 8.41 | 0.0003 | yes |
| 2022 tightening cycle | 1.59 | 0.2052 | no |

**structural break indicated at: 2008-09 financial crisis, COVID-19 shock**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | 9 | -0.203 | -0.083 | 0.0238 | 1.0018 @ h=12 |
| CPI-trim, y/y % | 10 | -0.103 | 0.007 | 0.0205 | 0.994 @ h=3 |
| Monthly real GDP by industry, y/y % | 1 | -0.401 | -0.300 | 0.0000 | 1.0139 @ h=12 |
| Unemployment rate (SA) | 1 | 0.198 | 0.115 | 0.0000 | 1.0158 @ h=12 |
| Target for the overnight rate | -2 | 0.149 | 0.070 | 0.0060 | 0.9977 @ h=12 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.20 (leads by 9 periods); Granger-causes at lag 1 (p=0.0238); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at monthly frequency · 380 overlapping observations (1995-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.887 | 0.888 | 0.002 | -1.93 | 1.004 |
| 3 | 0.654 | 0.656 | 0.003 | -1.69 | 1.002 |
| 6 | 0.379 | 0.391 | 0.012 | -1.50 | 1.003 |
| 12 | 0.047 | 0.052 | 0.005 | -0.77 | 1.002 |

Rolling 5-year correlation ranges -0.497 to 0.232 (latest -0.226) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.10 (leads by 10 periods); Granger-causes at lag 1 (p=0.0205); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: Valet CPI_TRIM · aligned at monthly frequency · 380 overlapping observations (1995-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.971 | 0.971 | 0.000 | -2.96 | 0.999 |
| 3 | 0.897 | 0.898 | 0.002 | -2.13 | 0.994 |
| 6 | 0.724 | 0.729 | 0.005 | -1.37 | 0.995 |
| 12 | 0.384 | 0.394 | 0.010 | -1.15 | 0.997 |

Rolling 5-year correlation ranges -0.142 to 0.564 (latest -0.105) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.40 (leads by 1 periods); Granger-causes at lag 1 (p=0.0); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at monthly frequency · 343 overlapping observations (1998-01-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.774 | 0.795 | 0.021 | -1.71 | 1.129 |
| 3 | 0.321 | 0.324 | 0.003 | -0.73 | 1.038 |
| 6 | 0.126 | 0.137 | 0.011 | -1.25 | 1.027 |
| 12 | 0.027 | 0.050 | 0.023 | 2.21 | 1.014 |

Rolling 5-year correlation ranges -0.914 to 0.375 (latest -0.364) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.20 (leads by 1 periods); Granger-causes at lag 1 (p=0.0); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at monthly frequency · 439 overlapping observations (1990-02-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.950 | 0.958 | 0.007 | 2.13 | 1.065 |
| 3 | 0.793 | 0.795 | 0.002 | 1.07 | 1.055 |
| 6 | 0.655 | 0.655 | 0.000 | 0.02 | 1.032 |
| 12 | 0.453 | 0.453 | 0.000 | 0.27 | 1.016 |

Rolling 5-year correlation ranges -0.556 to 0.835 (latest 0.108) — unstable.


### Target for the overnight rate

peak |ρ| = 0.15 (lags by 2 periods); Granger-causes at lag 1 (p=0.006); beats the AR benchmark out-of-sample at h=[12]; relationship unstable over time

Source: Valet V39079 · aligned at monthly frequency · 209 overlapping observations (2009-04-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.990 | 0.990 | 0.000 | -1.56 | 1.123 |
| 3 | 0.931 | 0.931 | 0.001 | -1.92 | 1.017 |
| 6 | 0.785 | 0.787 | 0.002 | -1.77 | 1.005 |
| 12 | 0.433 | 0.439 | 0.007 | -1.36 | 0.998 |

Rolling 5-year correlation ranges -0.225 to 0.504 (latest 0.43) — unstable.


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
