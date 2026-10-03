# EDA — BOS_LABOUR_SHORTAGE_INTENSITY

*Generated 2026-10-03T10:26:43 · Bank of Canada Valet · INDINF_BOS_LSI_Q*

> Intensity of labour shortages (balance of opinion, Business Outlook Survey)

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Target for the overnight rate, Total CPI inflation, y/y %, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 2 clear passes (CPI-trim, y/y %; Target for the overnight rate), 2 marginal passes (Total CPI inflation, y/y %; Unemployment rate (SA)), 1 fail (Monthly real GDP by industry, y/y %).

*Why:* Passes for 4 of 5 target(s). Strongest evidence is for CPI-trim, y/y %: it beats the AR benchmark out of sample at h=[1, 3, 12] (best RMSE ratio 0.925, a 7.5% gain); it Granger-causes it (p = 0.0000 at lag 1). Also a clear pass for Target for the overnight rate. Marginal for Total CPI inflation, y/y %: the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate. Marginal for Unemployment rate (SA): the pass rests only on an RMSE gain under 2%, so it would not survive a stricter gate. Fails all three tests for Monthly real GDP by industry, y/y %.

|  |  |
|---|---|
| Enter the model as | `level` — level |
| Why | already stationary in levels |
| Series read as | percent (forced by --units percent) |
| Order of integration | I(0) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | quarterly |
| History | 25.2 years (2001-01-01 → 2026-04-01, n=102) |

**Strengths**

- beats the AR benchmark for Total CPI inflation, y/y % at h=[1, 3]
- beats the AR benchmark for CPI-trim, y/y % at h=[1, 3, 12]
- beats the AR benchmark for Unemployment rate (SA) at h=[1, 3]
- beats the AR benchmark for Target for the overnight rate at h=[1, 3]

### How this verdict was reached

A variable passes for a target when ANY of the three tests below holds. Passing at least one target gives KEEP, passing none gives WEAK, and a correlation above 0.9 with something already on the shortlist downgrades KEEP to KEEP ONE.

| Test | Passes when | Threshold set in |
|---|---|---|
| Leads the target | peak \|correlation\| >= 0.3 at a positive lead | config.LEAD_CORR |
| Beats the AR benchmark | out-of-sample RMSE ratio < 1.0 at one or more horizons | relationships.oos_gain (fixed at 1.0) |
| Granger causality | lowest p-value across the tested lags < 0.05 | relationships.granger (fixed at 0.05) |

| Target | Leads | Beats AR benchmark | Granger | Result |
|---|---|---|---|---|
| Total CPI inflation, y/y % | no — ρ=-0.47 at lead -7 | yes — best ratio 0.993 (h=[1, 3]) | yes — p=0.0263 at lag 1 | PASS (marginal) |
| CPI-trim, y/y % | no — ρ=-0.57 at lead -7 | yes — best ratio 0.925 (h=[1, 3, 12]) | yes — p=0.0000 at lag 1 | **PASS** |
| Monthly real GDP by industry, y/y % | no — ρ=0.55 at lead 0 | no — best ratio 1.016 | no — p=0.1784 at lag 3 | fail |
| Unemployment rate (SA) | no — ρ=0.54 at lead -6 | yes — best ratio 0.990 (h=[1, 3]) | no — p=0.0572 at lag 1 | PASS (marginal) |
| Target for the overnight rate | no — ρ=-0.65 at lead -3 | yes — best ratio 0.943 (h=[1, 3]) | yes — p=0.0007 at lag 1 | **PASS** |

Passed 4 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** Balance of opinion in the Business Outlook Survey on whether labour shortages are more or less intense than a year earlier, quarterly from 2001.

**Channel.** The change in tightness rather than its level, so it should lead turning points in wage growth. Same survey channel into the Bank's own assessment.

**Typical lead.** Leads wage growth by 1 to 3 quarters and core inflation by 2 to 4.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 1 quarter later (HAC t = 2.05, p = 0.040), which is the sign theory expects: intensifying shortages mean rising wage pressure.
- The correlation peaks with the target 7 quarters ahead (ρ = -0.47): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.343 and 0.846 (latest 0.743) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 1 quarter later (HAC t = 3.49, p = 0.001), which is the sign theory expects: intensifying shortages feed wages and core inflation with a lag.
- The correlation peaks with the target 7 quarters ahead (ρ = -0.57): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.576 and 0.64 (latest 0.597) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected ?, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.328 at h=12), so the data say nothing reliable about direction.
- The correlation peaks in the same period (ρ = 0.55): the variable moves with the target, which helps nowcast it more than forecast it.
- The 5-year rolling correlation swings between -0.241 and 0.924 (latest 0.881) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected -, observed -: matches)

- A rise in the variable is followed by a lower target 1 quarter later (HAC t = -2.60, p = 0.009), which is the sign theory expects: firms short of labour keep hiring.
- The correlation peaks with the target 6 quarters ahead (ρ = 0.54): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.927 and 0.699 (latest -0.239) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 1 quarter later (HAC t = 2.06, p = 0.039), which is the sign theory expects: the Bank reads intensifying shortages as capacity pressure and tightens.
- The correlation peaks with the target 3 quarters ahead (ρ = -0.65): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.84 and 0.895 (latest -0.821) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (level), a shock fades by half in 4.6 quarters (about 1.1 years). That is slow-moving: a shock today still matters well into a 3-year projection, and a VAR will need enough lags to carry it.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 102 |
| Span | 2001-01-01 → 2026-04-01 |
| Frequency | quarterly (median gap 91.0 days) |
| Missing periods | 0 |
| Gaps | 0 |
| Duplicate dates | 0 |
| Longest flat run | 1 |
| Last observation | 2026-04-01 (2.0 periods ago) |
| Publication lag | — |

## 2. Transform choice

Transforms defined for this series: `level`, `diff`, `pct`, `yoy`, `diff2`.

Analysis below uses **`level`** (level).

## 3. Stationarity and order of integration

**I(0)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.0034 | yes | 0.1000 | stationary (both tests agree) |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.094 |
| Trend strength | 0.830 |
| Seasonal dummy F-test p | 0.1015 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.861 |
| Shock half-life | 4.6 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0000 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 102 | 5.088 | 31.122 | -65.000 | 6.000 | 74.000 | -0.08 |
| pre-2020 | 76 | 8.882 | 26.584 | -65.000 | 13.000 | 66.000 | -0.52 |
| 2020-2021 | 8 | 15.125 | 39.686 | -41.000 | 8.500 | 74.000 | 0.24 |
| post-2022 | 18 | -15.389 | 37.848 | -54.000 | -31.500 | 66.000 | 1.23 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

0 observations (0.00%) exceed a robust z-score of 4.0 using median/MAD.

CUSUM test on recursive residuals: p = 0.4252 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 0.28 | 0.7590 | no |
| COVID-19 shock | 0.54 | 0.5849 | no |
| 2022 tightening cycle | 3.02 | 0.0534 | no |

**no break detected at the tested dates**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | -7 | -0.472 | 0.376 | 0.0263 | 0.9929 @ h=1 |
| CPI-trim, y/y % | -7 | -0.573 | 0.086 | 0.0000 | 0.9249 @ h=1 |
| Monthly real GDP by industry, y/y % | 0 | 0.547 | 0.547 | 0.1784 | 1.0162 @ h=3 |
| Unemployment rate (SA) | -6 | 0.540 | -0.365 | 0.0572 | 0.9903 @ h=1 |
| Target for the overnight rate | -3 | -0.653 | -0.362 | 0.0007 | 0.9432 @ h=1 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.47 (lags by 7 periods); Granger-causes at lag 1 (p=0.0263); beats the AR benchmark out-of-sample at h=[1, 3]; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at quarterly frequency · 102 overlapping observations (2001-01-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.730 | 0.743 | 0.013 | 2.05 | 0.993 |
| 3 | 0.197 | 0.217 | 0.020 | 1.10 | 0.996 |
| 6 | 0.004 | 0.005 | 0.001 | -0.42 | 1.002 |
| 12 | 0.003 | 0.007 | 0.004 | -0.45 | 1.011 |

Rolling 5-year correlation ranges -0.343 to 0.846 (latest 0.743) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.57 (lags by 7 periods); Granger-causes at lag 1 (p=0.0); beats the AR benchmark out-of-sample at h=[1, 3, 12]; relationship unstable over time

Source: Valet CPI_TRIM · aligned at quarterly frequency · 102 overlapping observations (2001-01-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.909 | 0.926 | 0.018 | 3.49 | 0.925 |
| 3 | 0.524 | 0.592 | 0.068 | 2.28 | 0.961 |
| 6 | 0.174 | 0.195 | 0.020 | 1.53 | 1.016 |
| 12 | 0.038 | 0.062 | 0.024 | 1.96 | 0.995 |

Rolling 5-year correlation ranges -0.576 to 0.64 (latest 0.597) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.55 (moves contemporaneously with periods); no Granger causality (best p=0.1784); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at quarterly frequency · 102 overlapping observations (2001-01-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.375 | 0.378 | 0.003 | 0.66 | 1.036 |
| 3 | 0.004 | 0.004 | 0.001 | 0.27 | 1.016 |
| 6 | 0.043 | 0.053 | 0.011 | -0.88 | 1.025 |
| 12 | 0.004 | 0.024 | 0.021 | -0.98 | 1.033 |

Rolling 5-year correlation ranges -0.241 to 0.924 (latest 0.881) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.54 (lags by 6 periods); no Granger causality (best p=0.0572); beats the AR benchmark out-of-sample at h=[1, 3]; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at quarterly frequency · 102 overlapping observations (2001-01-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.527 | 0.543 | 0.016 | -2.60 | 0.990 |
| 3 | 0.137 | 0.203 | 0.066 | -2.41 | 1.000 |
| 6 | 0.009 | 0.063 | 0.054 | -1.54 | 1.044 |
| 12 | 0.037 | 0.066 | 0.029 | 0.99 | 1.007 |

Rolling 5-year correlation ranges -0.927 to 0.699 (latest -0.239) — unstable.


### Target for the overnight rate

peak |ρ| = 0.65 (lags by 3 periods); Granger-causes at lag 1 (p=0.0007); beats the AR benchmark out-of-sample at h=[1, 3]; relationship unstable over time

Source: Valet V39079 · aligned at quarterly frequency · 69 overlapping observations (2009-04-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.935 | 0.946 | 0.011 | 2.06 | 0.943 |
| 3 | 0.616 | 0.703 | 0.087 | 1.91 | 0.955 |
| 6 | 0.158 | 0.336 | 0.178 | 1.54 | 1.004 |
| 12 | 0.000 | 0.001 | 0.001 | 0.16 | — |

Rolling 5-year correlation ranges -0.84 to 0.895 (latest -0.821) — unstable.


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
