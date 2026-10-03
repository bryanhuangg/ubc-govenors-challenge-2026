# EDA — INFEXP_CONSENSUS

*Generated 2026-10-03T10:27:08 · Bank of Canada Valet · INDINF_EXPECTTWOTHREE_Q*

> CPI inflation: Consensus Forecasts - 2-3 years

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Target for the overnight rate, Total CPI inflation, y/y %, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 4 clear passes (Total CPI inflation, y/y %; CPI-trim, y/y %; Unemployment rate (SA); Target for the overnight rate), 1 marginal pass (Monthly real GDP by industry, y/y %).

*Why:* Passes for 5 of 5 target(s). Strongest evidence is for Target for the overnight rate: it leads it by 8 quarters with |ρ| = 0.49, above the 0.3 floor; it beats the AR benchmark out of sample at h=[1, 3, 6] (best RMSE ratio 0.883, a 11.7% gain); it Granger-causes it (p = 0.0011 at lag 1). Also a clear pass for Total CPI inflation, y/y %; CPI-trim, y/y %; Unemployment rate (SA). Marginal for Monthly real GDP by industry, y/y %: the pass rests only on Granger, so it would not survive a stricter gate.

|  |  |
|---|---|
| Enter the model as | `level` — level |
| Why | already stationary in levels |
| Series read as | percent (forced by --units percent) |
| Order of integration | I(0) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | quarterly |
| History | 33.5 years (1993-01-01 → 2026-07-01, n=135) |

**Strengths**

- beats the AR benchmark for Total CPI inflation, y/y % at h=[12]
- beats the AR benchmark for CPI-trim, y/y % at h=[12]
- beats the AR benchmark for Unemployment rate (SA) at h=[1, 3, 6, 12]
- leads Target for the overnight rate by 8 periods (|ρ|=0.49)
- beats the AR benchmark for Target for the overnight rate at h=[1, 3, 6]

### How this verdict was reached

A variable passes for a target when ANY of the three tests below holds. Passing at least one target gives KEEP, passing none gives WEAK, and a correlation above 0.9 with something already on the shortlist downgrades KEEP to KEEP ONE.

| Test | Passes when | Threshold set in |
|---|---|---|
| Leads the target | peak \|correlation\| >= 0.3 at a positive lead | config.LEAD_CORR |
| Beats the AR benchmark | out-of-sample RMSE ratio < 1.0 at one or more horizons | relationships.oos_gain (fixed at 1.0) |
| Granger causality | lowest p-value across the tested lags < 0.05 | relationships.granger (fixed at 0.05) |

| Target | Leads | Beats AR benchmark | Granger | Result |
|---|---|---|---|---|
| Total CPI inflation, y/y % | no — ρ=0.29 at lead -1 | yes — best ratio 0.979 (h=[12]) | no — p=0.2237 at lag 3 | **PASS** |
| CPI-trim, y/y % | no — ρ=0.41 at lead -1 | yes — best ratio 0.960 (h=[12]) | no — p=0.1257 at lag 4 | **PASS** |
| Monthly real GDP by industry, y/y % | no — ρ=-0.26 at lead -9 | no — best ratio 1.001 | yes — p=0.0090 at lag 12 | PASS (marginal) |
| Unemployment rate (SA) | no — ρ=-0.37 at lead -12 | yes — best ratio 0.968 (h=[1, 3, 6, 12]) | no — p=0.2518 at lag 3 | **PASS** |
| Target for the overnight rate | yes — ρ=0.49 at lead 8 | yes — best ratio 0.883 (h=[1, 3, 6]) | yes — p=0.0011 at lag 1 | **PASS** |

Passed 5 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** Average of professional forecasters' CPI inflation expectations for two to three years ahead, from Consensus Economics, quarterly from 1993.

**Channel.** Medium-term professional expectations: the clearest read on whether the target is credible. A rise means forecasters expect the Bank to miss, which feeds wage and price setting and forces a response.

**Typical lead.** Expectations feed into prices over 2 to 8 quarters.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected +, observed -: contradicts)

- A rise in the variable is followed by a lower target 12 quarters later (HAC t = -1.99, p = 0.046). **Counter-intuitive:** theory expects a positive sign (higher expected inflation is built into prices and wages). The usual explanation: professional expectations stayed near 2% through most of the sample, so the series has little variance to work with. Expect a Q&A question on this.
- The correlation peaks with the target 1 quarter ahead (ρ = 0.29): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.665 and 0.774 (latest 0.65) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected +, observed -: contradicts)

- A rise in the variable is followed by a lower target 12 quarters later (HAC t = -2.29, p = 0.022). **Counter-intuitive:** theory expects a positive sign (expectations anchor the persistent part of inflation that core measures). Check for a common driver or the policy reaction function before relying on it. Expect a Q&A question on this.
- The correlation peaks with the target 1 quarter ahead (ρ = 0.41): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.378 and 0.852 (latest 0.653) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected ?, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.150 at h=3), so the data say nothing reliable about direction.
- The correlation peaks with the target 9 quarters ahead (ρ = -0.26): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.747 and 0.602 (latest 0.602) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected ?, observed +: ambiguous)

- A rise in the variable is followed by a higher target 12 quarters later (HAC t = 2.10, p = 0.036). Theory is ambiguous here: demand strength (negative) against the tightening it invites (positive). The data side with the positive channel over this sample.
- The correlation peaks with the target 12 quarters ahead (ρ = -0.37): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.719 and 0.809 (latest -0.439) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 6 quarters later (HAC t = 2.07, p = 0.038), which is the sign theory expects: the Bank tightens when expectations drift above target.
- The correlation peaks with the variable 8 quarters ahead (ρ = 0.49), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.699 and 0.457 (latest -0.437) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (level), a shock fades by half in 1.9 quarters. Shocks are moderately persistent and play out within about a year.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 135 |
| Span | 1993-01-01 → 2026-07-01 |
| Frequency | quarterly (median gap 91.0 days) |
| Missing periods | 0 |
| Gaps | 0 |
| Duplicate dates | 0 |
| Longest flat run | 17 |
| Last observation | 2026-07-01 (1.0 periods ago) |
| Publication lag | — |

## 2. Transform choice

Transforms defined for this series: `level`, `log`, `diff`, `log_diff`, `pct`, `saar`, `yoy`, `diff2`.

Analysis below uses **`level`** (level).

## 3. Stationarity and order of integration

**I(0)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.000 |
| Trend strength | 0.563 |
| Seasonal dummy F-test p | 0.9182 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.697 |
| Shock half-life | 1.9 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0000 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 135 | 2.036 | 0.122 | 1.800 | 2.000 | 2.500 | 0.97 |
| pre-2020 | 108 | 2.028 | 0.130 | 1.800 | 2.000 | 2.500 | 1.10 |
| 2020-2021 | 8 | 2.062 | 0.074 | 2.000 | 2.050 | 2.200 | 0.66 |
| post-2022 | 19 | 2.074 | 0.073 | 2.000 | 2.100 | 2.200 | 0.43 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

0 observations (0.00%) exceed a robust z-score of 4.0 using median/MAD.

CUSUM test on recursive residuals: p = 0.8533 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 0.21 | 0.8075 | no |
| COVID-19 shock | 3.02 | 0.0521 | no |
| 2022 tightening cycle | 1.31 | 0.2739 | no |

**no break detected at the tested dates**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | -1 | 0.293 | 0.288 | 0.2237 | 0.9785 @ h=12 |
| CPI-trim, y/y % | -1 | 0.414 | 0.406 | 0.1257 | 0.9597 @ h=12 |
| Monthly real GDP by industry, y/y % | -9 | -0.256 | -0.222 | 0.0090 | 1.0012 @ h=1 |
| Unemployment rate (SA) | -12 | -0.373 | 0.358 | 0.2518 | 0.9676 @ h=12 |
| Target for the overnight rate | 8 | 0.486 | 0.062 | 0.0011 | 0.8831 @ h=6 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.29 (lags by 1 periods); no Granger causality (best p=0.2237); beats the AR benchmark out-of-sample at h=[12]; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at quarterly frequency · 127 overlapping observations (1995-01-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.728 | 0.729 | 0.002 | 0.89 | 1.001 |
| 3 | 0.204 | 0.205 | 0.001 | -0.29 | 1.010 |
| 6 | 0.004 | 0.007 | 0.003 | 0.50 | 1.002 |
| 12 | 0.003 | 0.052 | 0.049 | -1.99 | 0.979 |

Rolling 5-year correlation ranges -0.665 to 0.774 (latest 0.65) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.41 (lags by 1 periods); no Granger causality (best p=0.1257); beats the AR benchmark out-of-sample at h=[12]; relationship unstable over time

Source: Valet CPI_TRIM · aligned at quarterly frequency · 127 overlapping observations (1995-01-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.913 | 0.913 | 0.000 | 0.21 | 1.003 |
| 3 | 0.554 | 0.558 | 0.004 | -1.30 | 1.003 |
| 6 | 0.214 | 0.226 | 0.011 | -1.53 | 1.002 |
| 12 | 0.045 | 0.131 | 0.086 | -2.29 | 0.960 |

Rolling 5-year correlation ranges -0.378 to 0.852 (latest 0.653) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.26 (lags by 9 periods); Granger-causes at lag 12 (p=0.009); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at quarterly frequency · 115 overlapping observations (1998-01-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.429 | 0.433 | 0.004 | -1.40 | 1.001 |
| 3 | 0.020 | 0.045 | 0.025 | -1.44 | 1.003 |
| 6 | 0.021 | 0.029 | 0.009 | -0.63 | 1.008 |
| 12 | 0.001 | 0.001 | 0.000 | -0.11 | 1.008 |

Rolling 5-year correlation ranges -0.747 to 0.602 (latest 0.602) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.37 (lags by 12 periods); no Granger causality (best p=0.2518); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at quarterly frequency · 135 overlapping observations (1993-01-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.771 | 0.773 | 0.002 | 1.33 | 1.000 |
| 3 | 0.480 | 0.490 | 0.011 | 1.48 | 0.996 |
| 6 | 0.162 | 0.191 | 0.029 | 1.61 | 0.992 |
| 12 | 0.067 | 0.129 | 0.062 | 2.10 | 0.968 |

Rolling 5-year correlation ranges -0.719 to 0.809 (latest -0.439) — unstable.


### Target for the overnight rate

peak |ρ| = 0.49 (leads by 8 periods); Granger-causes at lag 1 (p=0.0011); beats the AR benchmark out-of-sample at h=[1, 3, 6]; relationship unstable over time

Source: Valet V39079 · aligned at quarterly frequency · 70 overlapping observations (2009-04-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.936 | 0.945 | 0.010 | 1.87 | 0.942 |
| 3 | 0.616 | 0.698 | 0.083 | 1.92 | 0.898 |
| 6 | 0.158 | 0.362 | 0.204 | 2.07 | 0.883 |
| 12 | 0.000 | 0.068 | 0.068 | 1.94 | — |

Rolling 5-year correlation ranges -0.699 to 0.457 (latest -0.437) — unstable.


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
