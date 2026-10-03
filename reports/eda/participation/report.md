# EDA — PARTICIPATION

*Generated 2026-10-03T10:24:43 · Statistics Canada · v2062816 (table 14100287)*

> Canada;Participation rate;Total - Gender;15 years and over;Estimate;Seasonally adjusted

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Target for the overnight rate, Total CPI inflation, y/y %, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 1 clear pass (Monthly real GDP by industry, y/y %), 4 marginal passes (Total CPI inflation, y/y %; CPI-trim, y/y %; Unemployment rate (SA); Target for the overnight rate).

*Why:* Passes for 5 of 5 target(s). Strongest evidence is for Monthly real GDP by industry, y/y %: it leads it by 10 months with |ρ| = 0.31, above the 0.3 floor; it Granger-causes it (p = 0.0000 at lag 1). Marginal for Total CPI inflation, y/y %: the pass rests only on Granger, so it would not survive a stricter gate. Marginal for CPI-trim, y/y %: the pass rests only on Granger, so it would not survive a stricter gate. Marginal for Unemployment rate (SA): the pass rests only on Granger, so it would not survive a stricter gate. Marginal for Target for the overnight rate: the pass rests only on Granger, so it would not survive a stricter gate.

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

- leads Monthly real GDP by industry, y/y % by 10 periods (|ρ|=0.31)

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
| Total CPI inflation, y/y % | no — ρ=0.12 at lead 10 | no — best ratio 1.003 | yes — p=0.0000 at lag 10 | PASS (marginal) |
| CPI-trim, y/y % | no — ρ=0.05 at lead 11 | no — best ratio 1.002 | yes — p=0.0446 at lag 11 | PASS (marginal) |
| Monthly real GDP by industry, y/y % | yes — ρ=0.31 at lead 10 | no — best ratio 1.012 | yes — p=0.0000 at lag 1 | **PASS** |
| Unemployment rate (SA) | no — ρ=0.14 at lead -2 | no — best ratio 1.022 | yes — p=0.0000 at lag 1 | PASS (marginal) |
| Target for the overnight rate | no — ρ=-0.06 at lead -2 | no — best ratio 1.002 | yes — p=0.0043 at lag 2 | PASS (marginal) |

Passed 5 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** Labour force as a share of the population aged 15 and over, seasonally adjusted, monthly from 1976.

**Channel.** Labour supply. A rising participation rate adds workers without adding demand, which lowers wage pressure and lets the economy grow faster without inflation. It also moves with ageing, so a falling trend is supply, not slack.

**Typical lead.** Supply effects on wages and prices take a year or more.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected -, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.079 at h=1), so the data say nothing reliable about direction. Theory expects a negative sign: more labour supply relieves wage pressure.
- The correlation peaks with the variable 10 months ahead (ρ = 0.12), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.299 and 0.481 (latest 0.037) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected -, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.078 at h=3), so the data say nothing reliable about direction. Theory expects a negative sign: more labour supply relieves wage pressure in core.
- The correlation peaks with the variable 11 months ahead (ρ = 0.05), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.29 and 0.301 (latest 0.046) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected +, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.066 at h=1), so the data say nothing reliable about direction. Theory expects a positive sign: more workers raise potential and actual output.
- The correlation peaks with the variable 10 months ahead (ρ = 0.31), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.503 and 0.899 (latest 0.033) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected +, observed -: contradicts)

- A rise in the variable is followed by a lower target 1 month later (HAC t = -3.18, p = 0.002). **Counter-intuitive:** theory expects a positive sign (new entrants count as unemployed until hired, so participation rises before unemployment falls). The usual explanation: discouraged workers leave in downturns, so participation and unemployment often move opposite ways. Expect a Q&A question on this.
- The correlation peaks with the target 2 months ahead (ρ = 0.14): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.803 and 0.602 (latest 0.007) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected -, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.230 at h=1), so the data say nothing reliable about direction. Theory expects a negative sign: a supply expansion lets the Bank keep rates lower for the same growth.
- The correlation peaks with the target 2 months ahead (ρ = -0.06): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.236 and 0.173 (latest -0.013) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (first difference), a shock fades by half in 0.3 months. That is fast: period-to-period moves are mostly noise, and the information is in the cumulated change, not the latest print.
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
| `level` | 0.4143 | no | 0.0323 | non-stationary (both tests agree) |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.090 |
| Trend strength | 0.861 |
| Seasonal dummy F-test p | 0.3117 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.135 |
| Shock half-life | 0.3 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0000 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 440 | 66.097 | 0.964 | 60.100 | 65.900 | 67.700 | -0.61 |
| pre-2020 | 360 | 66.279 | 0.900 | 64.400 | 66.100 | 67.700 | -0.14 |
| 2020-2021 | 24 | 64.929 | 1.385 | 60.100 | 65.450 | 66.000 | -2.43 |
| post-2022 | 56 | 65.432 | 0.276 | 64.900 | 65.400 | 65.900 | -0.15 |

### `diff`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 439 | -0.006 | 0.290 | -3.600 | 0.000 | 2.700 | -3.12 |
| pre-2020 | 359 | -0.005 | 0.133 | -0.400 | 0.000 | 0.400 | -0.17 |
| 2020-2021 | 24 | 0.000 | 1.131 | -3.600 | 0.050 | 2.700 | -1.03 |
| post-2022 | 56 | -0.014 | 0.143 | -0.400 | 0.000 | 0.300 | -0.35 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

6 observations (1.37%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 2020-04-01 | -3.600 | -24.28 |
| 2020-06-01 | 2.700 | 18.21 |
| 2020-03-01 | -2.200 | -14.84 |
| 2020-05-01 | 1.500 | 10.12 |
| 2020-09-01 | 0.700 | 4.72 |
| 2021-06-01 | 0.600 | 4.05 |

CUSUM test on recursive residuals: p = 0.4756 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 4.79 | 0.0087 | yes |
| COVID-19 shock | 7.05 | 0.0010 | yes |
| 2022 tightening cycle | 0.65 | 0.5224 | no |

**structural break indicated at: 2008-09 financial crisis, COVID-19 shock**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | 10 | 0.124 | 0.011 | 0.0000 | 1.0033 @ h=3 |
| CPI-trim, y/y % | 11 | 0.053 | -0.011 | 0.0446 | 1.0016 @ h=3 |
| Monthly real GDP by industry, y/y % | 10 | 0.308 | 0.111 | 0.0000 | 1.0122 @ h=6 |
| Unemployment rate (SA) | -2 | 0.137 | -0.010 | 0.0000 | 1.0217 @ h=12 |
| Target for the overnight rate | -2 | -0.063 | -0.009 | 0.0043 | 1.0018 @ h=12 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.12 (leads by 10 periods); Granger-causes at lag 10 (p=0.0); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at monthly frequency · 380 overlapping observations (1995-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.887 | 0.888 | 0.001 | 1.76 | 1.006 |
| 3 | 0.654 | 0.654 | 0.000 | 0.50 | 1.003 |
| 6 | 0.379 | 0.379 | 0.000 | 0.76 | 1.004 |
| 12 | 0.047 | 0.050 | 0.003 | 1.10 | 1.006 |

Rolling 5-year correlation ranges -0.299 to 0.481 (latest 0.037) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.05 (leads by 11 periods); Granger-causes at lag 11 (p=0.0446); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet CPI_TRIM · aligned at monthly frequency · 380 overlapping observations (1995-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.971 | 0.971 | 0.000 | 1.36 | 1.004 |
| 3 | 0.897 | 0.897 | 0.000 | 1.76 | 1.002 |
| 6 | 0.724 | 0.724 | 0.000 | 1.39 | 1.002 |
| 12 | 0.384 | 0.387 | 0.003 | 1.74 | 1.003 |

Rolling 5-year correlation ranges -0.29 to 0.301 (latest 0.046) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.31 (leads by 10 periods); Granger-causes at lag 1 (p=0.0); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at monthly frequency · 343 overlapping observations (1998-01-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.774 | 0.788 | 0.013 | 1.84 | 1.110 |
| 3 | 0.321 | 0.321 | 0.000 | -0.03 | 1.024 |
| 6 | 0.126 | 0.126 | 0.001 | 0.88 | 1.012 |
| 12 | 0.027 | 0.036 | 0.009 | -1.58 | 1.036 |

Rolling 5-year correlation ranges -0.503 to 0.899 (latest 0.033) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.14 (lags by 2 periods); Granger-causes at lag 1 (p=0.0); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at monthly frequency · 439 overlapping observations (1990-02-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.950 | 0.962 | 0.012 | -3.18 | 1.022 |
| 3 | 0.793 | 0.801 | 0.007 | -2.23 | 1.037 |
| 6 | 0.655 | 0.657 | 0.002 | -1.04 | 1.029 |
| 12 | 0.453 | 0.455 | 0.003 | -1.12 | 1.022 |

Rolling 5-year correlation ranges -0.803 to 0.602 (latest 0.007) — unstable.


### Target for the overnight rate

peak |ρ| = 0.06 (lags by 2 periods); Granger-causes at lag 2 (p=0.0043); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet V39079 · aligned at monthly frequency · 209 overlapping observations (2009-04-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.990 | 0.990 | 0.000 | 1.20 | 1.092 |
| 3 | 0.931 | 0.931 | 0.000 | 1.12 | 1.013 |
| 6 | 0.785 | 0.785 | 0.000 | 1.08 | 1.004 |
| 12 | 0.433 | 0.433 | 0.001 | 1.20 | 1.002 |

Rolling 5-year correlation ranges -0.236 to 0.173 (latest -0.013) — unstable.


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
