# EDA — LMI

*Generated 2026-10-03T10:26:53 · Bank of Canada Valet · INDINF_LMI_Q*

> Labour market indicator (LMI)

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Target for the overnight rate, Total CPI inflation, y/y %, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 3 clear passes (Total CPI inflation, y/y %; Unemployment rate (SA); Target for the overnight rate), 2 marginal passes (CPI-trim, y/y %; Monthly real GDP by industry, y/y %).

*Why:* Passes for 5 of 5 target(s). Strongest evidence is for Target for the overnight rate: it leads it by 3 quarters with |ρ| = 0.69, above the 0.3 floor; it beats the AR benchmark out of sample at h=[1, 3, 6] (best RMSE ratio 0.918, a 8.2% gain); it Granger-causes it (p = 0.0001 at lag 1). Also a clear pass for Total CPI inflation, y/y %; Unemployment rate (SA). Marginal for CPI-trim, y/y %: the pass rests only on Granger, so it would not survive a stricter gate. Marginal for Monthly real GDP by industry, y/y %: the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate.

|  |  |
|---|---|
| Enter the model as | `level` — level |
| Why | already stationary in levels |
| Series read as | percent (forced by --units percent) |
| Order of integration | I(0) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | quarterly |
| History | 23.2 years (2003-01-01 → 2026-04-01, n=94) |

**Strengths**

- beats the AR benchmark for Total CPI inflation, y/y % at h=[3, 6]
- beats the AR benchmark for Monthly real GDP by industry, y/y % at h=[3]
- beats the AR benchmark for Unemployment rate (SA) at h=[3, 6]
- leads Target for the overnight rate by 3 periods (|ρ|=0.69)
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
| Total CPI inflation, y/y % | no — ρ=-0.61 at lead 0 | yes — best ratio 0.916 (h=[3, 6]) | yes — p=0.0019 at lag 9 | **PASS** |
| CPI-trim, y/y % | no — ρ=-0.60 at lead 0 | no — best ratio 1.012 | yes — p=0.0000 at lag 9 | PASS (marginal) |
| Monthly real GDP by industry, y/y % | no — ρ=-0.60 at lead 0 | yes — best ratio 0.982 (h=[3]) | yes — p=0.0000 at lag 4 | PASS (marginal) |
| Unemployment rate (SA) | no — ρ=0.96 at lead 0 | yes — best ratio 0.959 (h=[3, 6]) | yes — p=0.0000 at lag 1 | **PASS** |
| Target for the overnight rate | yes — ρ=-0.69 at lead 3 | yes — best ratio 0.918 (h=[1, 3, 6]) | yes — p=0.0001 at lag 1 | **PASS** |

Passed 5 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** The Bank's composite of eight labour-market measures (unemployment, participation, hours, long-term unemployment, wages and others), scaled to the unemployment rate, quarterly from 2003.

**Channel.** A broader slack measure than the unemployment rate alone, built to catch underemployment, discouraged workers and hours. It reads like an unemployment rate, so it works through the same Phillips-curve channel.

**Typical lead.** Slack feeds into core inflation over 2 to 6 quarters.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected -, observed +: contradicts)

- A rise in the variable is followed by a higher target 6 quarters later (HAC t = 2.64, p = 0.008). **Counter-intuitive:** theory expects a negative sign (more slack weakens wage growth and pricing power). The usual explanation: headline follows energy more than slack. Expect a Q&A question on this.
- The correlation peaks in the same period (ρ = -0.61): the variable moves with the target, which helps nowcast it more than forecast it.
- The 5-year rolling correlation swings between -0.828 and 0.772 (latest -0.807) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected -, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.087 at h=6), so the data say nothing reliable about direction. Theory expects a negative sign: core inflation responds to domestic slack (the Phillips curve).
- The correlation peaks in the same period (ρ = -0.60): the variable moves with the target, which helps nowcast it more than forecast it.
- The 5-year rolling correlation swings between -0.85 and 0.588 (latest -0.841) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected -, observed +: contradicts)

- A rise in the variable is followed by a higher target 3 quarters later (HAC t = 3.25, p = 0.001). **Counter-intuitive:** theory expects a negative sign (Okun's law: rising slack comes with weaker output). The usual explanation: the indicator lags the cycle like the unemployment rate. Expect a Q&A question on this.
- The correlation peaks in the same period (ρ = -0.60): the variable moves with the target, which helps nowcast it more than forecast it.
- The 5-year rolling correlation swings between -0.964 and 0.692 (latest -0.366) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 3 quarters later (HAC t = 3.47, p = 0.001), which is the sign theory expects: the indicator is built around and scaled to the unemployment rate.
- The correlation peaks in the same period (ρ = 0.96): the variable moves with the target, which helps nowcast it more than forecast it.
- The 5-year rolling correlation stays between 0.738 and 0.994 (latest 0.984), so the relationship has held across regimes.

**Target for the overnight rate** (expected -, observed -: matches)

- A rise in the variable is followed by a lower target 1 quarter later (HAC t = -1.97, p = 0.049), which is the sign theory expects: the Bank cuts when slack opens up.
- The correlation peaks with the variable 3 quarters ahead (ρ = -0.69), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.899 and 0.468 (latest -0.181) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (level), a shock fades by half in 2.7 quarters. Shocks are moderately persistent and play out within about a year.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 94 |
| Span | 2003-01-01 → 2026-04-01 |
| Frequency | quarterly (median gap 91.0 days) |
| Missing periods | 0 |
| Gaps | 0 |
| Duplicate dates | 0 |
| Longest flat run | 4 |
| Last observation | 2026-04-01 (2.0 periods ago) |
| Publication lag | — |

## 2. Transform choice

Transforms defined for this series: `level`, `log`, `diff`, `log_diff`, `pct`, `saar`, `yoy`, `diff2`.

Analysis below uses **`level`** (level).

## 3. Stationarity and order of integration

**I(0)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.0118 | yes | 0.0897 | stationary (both tests agree) |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.011 |
| Trend strength | 0.669 |
| Seasonal dummy F-test p | 0.6183 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.773 |
| Shock half-life | 2.7 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0000 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 94 | 6.929 | 1.071 | 4.900 | 7.050 | 13.000 | 1.84 |
| pre-2020 | 68 | 7.063 | 0.648 | 5.600 | 7.100 | 8.500 | -0.00 |
| 2020-2021 | 8 | 8.325 | 2.176 | 5.900 | 8.000 | 13.000 | 1.22 |
| post-2022 | 18 | 5.800 | 0.573 | 4.900 | 5.900 | 6.500 | -0.21 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

1 observations (1.06%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 2020-04-01 | 13.000 | 6.17 |

CUSUM test on recursive residuals: p = 0.0612 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 0.09 | 0.9136 | no |
| COVID-19 shock | 1.40 | 0.2527 | no |
| 2022 tightening cycle | 1.49 | 0.2316 | no |

**no break detected at the tested dates**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | 0 | -0.607 | -0.607 | 0.0019 | 0.916 @ h=6 |
| CPI-trim, y/y % | 0 | -0.596 | -0.596 | 0.0000 | 1.0121 @ h=6 |
| Monthly real GDP by industry, y/y % | 0 | -0.601 | -0.601 | 0.0000 | 0.9817 @ h=3 |
| Unemployment rate (SA) | 0 | 0.960 | 0.960 | 0.0000 | 0.9586 @ h=3 |
| Target for the overnight rate | 3 | -0.693 | -0.569 | 0.0001 | 0.9178 @ h=3 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.61 (moves contemporaneously with periods); Granger-causes at lag 9 (p=0.0019); beats the AR benchmark out-of-sample at h=[3, 6]; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at quarterly frequency · 94 overlapping observations (2003-01-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.756 | 0.758 | 0.002 | -1.01 | 1.018 |
| 3 | 0.247 | 0.258 | 0.010 | 1.03 | 0.996 |
| 6 | 0.002 | 0.158 | 0.155 | 2.64 | 0.916 |
| 12 | 0.004 | 0.022 | 0.018 | -0.91 | 1.110 |

Rolling 5-year correlation ranges -0.828 to 0.772 (latest -0.807) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.60 (moves contemporaneously with periods); Granger-causes at lag 9 (p=0.0); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet CPI_TRIM · aligned at quarterly frequency · 94 overlapping observations (2003-01-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.911 | 0.911 | 0.000 | -0.57 | 1.063 |
| 3 | 0.528 | 0.529 | 0.001 | 0.26 | 1.078 |
| 6 | 0.175 | 0.260 | 0.085 | 1.71 | 1.012 |
| 12 | 0.041 | 0.041 | 0.000 | -0.06 | 1.155 |

Rolling 5-year correlation ranges -0.85 to 0.588 (latest -0.841) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.60 (moves contemporaneously with periods); Granger-causes at lag 4 (p=0.0); beats the AR benchmark out-of-sample at h=[3]; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at quarterly frequency · 94 overlapping observations (2003-01-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.374 | 0.374 | 0.001 | 0.39 | 1.033 |
| 3 | 0.005 | 0.116 | 0.111 | 3.25 | 0.982 |
| 6 | 0.047 | 0.138 | 0.092 | 2.33 | 1.068 |
| 12 | 0.004 | 0.009 | 0.005 | -0.58 | 1.020 |

Rolling 5-year correlation ranges -0.964 to 0.692 (latest -0.366) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.96 (moves contemporaneously with periods); Granger-causes at lag 1 (p=0.0); beats the AR benchmark out-of-sample at h=[3, 6]; relationship stable

Source: StatCan v2062815 (14-10-0287-01) · aligned at quarterly frequency · 94 overlapping observations (2003-01-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.520 | 0.703 | 0.183 | 2.01 | 1.073 |
| 3 | 0.128 | 0.230 | 0.102 | 3.47 | 0.959 |
| 6 | 0.014 | 0.085 | 0.071 | 2.00 | 0.985 |
| 12 | 0.037 | 0.037 | 0.000 | -0.03 | 1.053 |

Rolling 5-year correlation ranges 0.738 to 0.994 (latest 0.984) — stable.


### Target for the overnight rate

peak |ρ| = 0.69 (leads by 3 periods); Granger-causes at lag 1 (p=0.0001); beats the AR benchmark out-of-sample at h=[1, 3, 6]; relationship unstable over time

Source: Valet V39079 · aligned at quarterly frequency · 69 overlapping observations (2009-04-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.935 | 0.948 | 0.013 | -1.97 | 0.964 |
| 3 | 0.616 | 0.708 | 0.092 | -1.64 | 0.918 |
| 6 | 0.158 | 0.325 | 0.167 | -1.48 | 0.945 |
| 12 | 0.000 | 0.040 | 0.040 | 0.93 | — |

Rolling 5-year correlation ranges -0.899 to 0.468 (latest -0.181) — unstable.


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
