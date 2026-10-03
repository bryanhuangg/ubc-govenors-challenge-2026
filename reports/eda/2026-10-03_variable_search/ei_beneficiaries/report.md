# EDA — EI_BENEFICIARIES

*Generated 2026-10-03T10:26:04 · Statistics Canada · v64549350 (table 14100011)*

> Canada;Regular benefits;Both sexes;15 years and over

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Target for the overnight rate, Total CPI inflation, y/y %, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 5 clear passes (Total CPI inflation, y/y %; CPI-trim, y/y %; Monthly real GDP by industry, y/y %; Unemployment rate (SA); Target for the overnight rate).

*Why:* Passes for 5 of 5 target(s). Strongest evidence is for Total CPI inflation, y/y %: it leads it by 12 months with |ρ| = 0.56, above the 0.3 floor; it beats the AR benchmark out of sample at h=[3, 6, 12] (best RMSE ratio 0.821, a 17.9% gain); it Granger-causes it (p = 0.0002 at lag 9). Also a clear pass for CPI-trim, y/y %; Monthly real GDP by industry, y/y %; Unemployment rate (SA); Target for the overnight rate.

|  |  |
|---|---|
| Enter the model as | `level` — level |
| Why | already stationary in levels |
| Series read as | index or price level (forced by --units level) |
| Order of integration | I(0) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | monthly |
| History | 29.5 years (1997-01-01 → 2026-07-01, n=355) |

**Strengths**

- leads Total CPI inflation, y/y % by 12 periods (|ρ|=0.56)
- beats the AR benchmark for Total CPI inflation, y/y % at h=[3, 6, 12]
- leads CPI-trim, y/y % by 12 periods (|ρ|=0.41)
- beats the AR benchmark for CPI-trim, y/y % at h=[3, 6, 12]
- beats the AR benchmark for Monthly real GDP by industry, y/y % at h=[6, 12]
- beats the AR benchmark for Unemployment rate (SA) at h=[6, 12]
- leads Target for the overnight rate by 2 periods (|ρ|=0.39)

**Red flags**

- publication lag of 78 days limits nowcasting use
- 6.2% of observations are outliers

### How this verdict was reached

A variable passes for a target when ANY of the three tests below holds. Passing at least one target gives KEEP, passing none gives WEAK, and a correlation above 0.9 with something already on the shortlist downgrades KEEP to KEEP ONE.

| Test | Passes when | Threshold set in |
|---|---|---|
| Leads the target | peak \|correlation\| >= 0.3 at a positive lead | config.LEAD_CORR |
| Beats the AR benchmark | out-of-sample RMSE ratio < 1.0 at one or more horizons | relationships.oos_gain (fixed at 1.0) |
| Granger causality | lowest p-value across the tested lags < 0.05 | relationships.granger (fixed at 0.05) |

| Target | Leads | Beats AR benchmark | Granger | Result |
|---|---|---|---|---|
| Total CPI inflation, y/y % | yes — ρ=0.56 at lead 12 | yes — best ratio 0.821 (h=[3, 6, 12]) | yes — p=0.0002 at lag 9 | **PASS** |
| CPI-trim, y/y % | yes — ρ=0.41 at lead 12 | yes — best ratio 0.868 (h=[3, 6, 12]) | yes — p=0.0008 at lag 3 | **PASS** |
| Monthly real GDP by industry, y/y % | no — ρ=-0.60 at lead -9 | yes — best ratio 0.975 (h=[6, 12]) | yes — p=0.0000 at lag 6 | **PASS** |
| Unemployment rate (SA) | no — ρ=0.68 at lead -7 | yes — best ratio 0.963 (h=[6, 12]) | yes — p=0.0205 at lag 8 | **PASS** |
| Target for the overnight rate | yes — ρ=-0.39 at lead 2 | no — best ratio 1.000 | no — p=0.0604 at lag 12 | **PASS** |

Passed 5 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** People receiving regular Employment Insurance benefits, seasonally adjusted, monthly from 1997. Enters as year-over-year growth.

**Channel.** Administrative count of recent job losers with enough insured hours to qualify, so it tracks layoffs in the formal sector promptly and without survey noise. Rising beneficiaries mean rising slack.

**Typical lead.** Moves with or slightly ahead of the unemployment rate; feeds inflation over 2 to 6 quarters.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected -, observed -: matches)

- A rise in the variable is followed by a lower target 3 months later (HAC t = 4.46, p = 0.000), which is the sign theory expects: layoffs mean slack and weaker spending.
- The correlation peaks with the variable 12 months ahead (ρ = 0.56), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.841 and 0.652 (latest -0.0) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected -, observed -: matches)

- A rise in the variable is followed by a lower target 6 months later (HAC t = 4.38, p = 0.000), which is the sign theory expects: slack lowers core inflation through wages.
- The correlation peaks with the variable 12 months ahead (ρ = 0.41), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.748 and 0.558 (latest -0.128) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected -, observed -: matches)

- A rise in the variable is followed by a lower target 12 months later (HAC t = 3.89, p = 0.000), which is the sign theory expects: layoffs follow and confirm a fall in output.
- The correlation peaks with the target 9 months ahead (ρ = -0.60): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.887 and 0.734 (latest 0.381) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected +, observed -: contradicts)

- A rise in the variable is followed by a lower target 12 months later (HAC t = -3.74, p = 0.000). **Counter-intuitive:** theory expects a positive sign (beneficiaries are a subset of the unemployed). Check for a common driver or the policy reaction function before relying on it. Expect a Q&A question on this.
- The correlation peaks with the target 7 months ahead (ρ = 0.68): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.14 and 0.992 (latest 0.434) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected -, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.212 at h=1), so the data say nothing reliable about direction. Theory expects a negative sign: the Bank cuts when layoffs mount.
- The correlation peaks with the variable 2 months ahead (ρ = -0.39), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.963 and 0.132 (latest -0.611) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (level), a shock fades by half in 9.8 months. Shocks are moderately persistent and play out within about a year.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 355 |
| Span | 1997-01-01 → 2026-07-01 |
| Frequency | monthly (median gap 31.0 days) |
| Missing periods | 0 |
| Gaps | 0 |
| Duplicate dates | 0 |
| Longest flat run | 0 |
| Last observation | 2026-07-01 (3.0 periods ago) |
| Publication lag | 78 days |

## 2. Transform choice

Transforms defined for this series: `level`, `log`, `diff`, `log_diff`, `pct`, `saar`, `yoy`, `diff2`.

Analysis below uses **`level`** (level).

## 3. Stationarity and order of integration

**I(0)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.0003 | yes | 0.1000 | stationary (both tests agree) |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.000 |
| Trend strength | 0.778 |
| Seasonal dummy F-test p | 0.9717 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.932 |
| Shock half-life | 9.8 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0000 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 355 | 581,440.986 | 190,141.466 | 164,260.000 | 544,620.000 | 1,653,980.000 | 3.82 |
| pre-2020 | 276 | 562,960.362 | 74,953.726 | 433,510.000 | 549,795.000 | 821,520.000 | 1.31 |
| 2020-2021 | 24 | 989,831.667 | 534,700.391 | 164,260.000 | 1,035,415.000 | 1,653,980.000 | -0.12 |
| post-2022 | 55 | 495,973.273 | 57,550.700 | 394,260.000 | 487,530.000 | 674,460.000 | 0.28 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

22 observations (6.20%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 2021-05-01 | 1,653,980.000 | 18.92 |
| 2021-04-01 | 1,615,950.000 | 18.28 |
| 2021-06-01 | 1,611,910.000 | 18.21 |
| 2021-02-01 | 1,587,790.000 | 17.80 |
| 2021-01-01 | 1,558,340.000 | 17.29 |
| 2021-07-01 | 1,523,190.000 | 16.69 |
| 2021-03-01 | 1,493,920.000 | 16.19 |
| 2021-08-01 | 1,474,860.000 | 15.87 |
| 2020-12-01 | 1,372,770.000 | 14.13 |
| 2020-10-01 | 1,344,700.000 | 13.65 |
| 2020-11-01 | 1,329,750.000 | 13.39 |
| 2021-09-01 | 1,303,460.000 | 12.94 |

CUSUM test on recursive residuals: p = 0.4873 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 0.15 | 0.8613 | no |
| COVID-19 shock | 1.07 | 0.3449 | no |
| 2022 tightening cycle | 0.29 | 0.7471 | no |

**no break detected at the tested dates**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | 12 | 0.564 | -0.071 | 0.0002 | 0.8214 @ h=12 |
| CPI-trim, y/y % | 12 | 0.406 | -0.070 | 0.0008 | 0.8678 @ h=12 |
| Monthly real GDP by industry, y/y % | -9 | -0.603 | 0.122 | 0.0000 | 0.9747 @ h=12 |
| Unemployment rate (SA) | -7 | 0.682 | 0.368 | 0.0205 | 0.9625 @ h=12 |
| Target for the overnight rate | 2 | -0.391 | -0.388 | 0.0604 | 1.0001 @ h=12 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.56 (leads by 12 periods); Granger-causes at lag 9 (p=0.0002); beats the AR benchmark out-of-sample at h=[3, 6, 12]; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at monthly frequency · 355 overlapping observations (1997-01-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.890 | 0.892 | 0.002 | 2.40 | 1.002 |
| 3 | 0.661 | 0.685 | 0.024 | 4.46 | 0.979 |
| 6 | 0.386 | 0.491 | 0.105 | 8.18 | 0.925 |
| 12 | 0.047 | 0.383 | 0.336 | 6.30 | 0.821 |

Rolling 5-year correlation ranges -0.841 to 0.652 (latest -0.0) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.41 (leads by 12 periods); Granger-causes at lag 3 (p=0.0008); beats the AR benchmark out-of-sample at h=[3, 6, 12]; relationship unstable over time

Source: Valet CPI_TRIM · aligned at monthly frequency · 355 overlapping observations (1997-01-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.972 | 0.972 | 0.001 | 3.13 | 1.004 |
| 3 | 0.900 | 0.909 | 0.009 | 3.73 | 0.978 |
| 6 | 0.729 | 0.775 | 0.046 | 4.38 | 0.940 |
| 12 | 0.383 | 0.585 | 0.203 | 3.95 | 0.868 |

Rolling 5-year correlation ranges -0.748 to 0.558 (latest -0.128) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.60 (lags by 9 periods); Granger-causes at lag 6 (p=0.0); beats the AR benchmark out-of-sample at h=[6, 12]; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at monthly frequency · 343 overlapping observations (1998-01-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.774 | 0.779 | 0.005 | 0.75 | 1.042 |
| 3 | 0.321 | 0.376 | 0.055 | 1.44 | 1.013 |
| 6 | 0.126 | 0.235 | 0.110 | 2.19 | 0.982 |
| 12 | 0.027 | 0.156 | 0.129 | 3.89 | 0.975 |

Rolling 5-year correlation ranges -0.887 to 0.734 (latest 0.381) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.68 (lags by 7 periods); Granger-causes at lag 8 (p=0.0205); beats the AR benchmark out-of-sample at h=[6, 12]; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at monthly frequency · 355 overlapping observations (1997-01-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.889 | 0.889 | 0.000 | -0.35 | 1.037 |
| 3 | 0.549 | 0.550 | 0.001 | -0.53 | 1.011 |
| 6 | 0.313 | 0.326 | 0.013 | -1.59 | 0.997 |
| 12 | 0.073 | 0.152 | 0.079 | -3.74 | 0.963 |

Rolling 5-year correlation ranges -0.14 to 0.992 (latest 0.434) — unstable.


### Target for the overnight rate

peak |ρ| = 0.39 (leads by 2 periods); no Granger causality (best p=0.0604); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet V39079 · aligned at monthly frequency · 208 overlapping observations (2009-04-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.990 | 0.990 | 0.000 | -1.25 | 1.002 |
| 3 | 0.931 | 0.931 | 0.000 | -1.23 | 1.001 |
| 6 | 0.785 | 0.786 | 0.001 | -1.06 | 1.001 |
| 12 | 0.433 | 0.438 | 0.005 | 1.10 | 1.000 |

Rolling 5-year correlation ranges -0.963 to 0.132 (latest -0.611) — unstable.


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
