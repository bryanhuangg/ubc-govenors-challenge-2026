# EDA — OUTPUT_GAP

*Generated 2026-10-03T10:17:09 · Bank of Canada Valet · INDINF_OUTGAPMPR_Q*

> Current MPR output gap (%)

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Target for the overnight rate, Total CPI inflation, y/y %, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 4 clear passes (Total CPI inflation, y/y %; CPI-trim, y/y %; Unemployment rate (SA); Target for the overnight rate), 1 marginal pass (Monthly real GDP by industry, y/y %).

*Why:* Passes for 5 of 5 target(s). Strongest evidence is for Target for the overnight rate: it leads it by 3 quarters with |ρ| = 0.59, above the 0.3 floor; it beats the AR benchmark out of sample at h=[1, 3] (best RMSE ratio 0.958, a 4.2% gain); it Granger-causes it (p = 0.0003 at lag 1). Also a clear pass for Total CPI inflation, y/y %; CPI-trim, y/y %; Unemployment rate (SA). Marginal for Monthly real GDP by industry, y/y %: the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate.

|  |  |
|---|---|
| Enter the model as | `level` — level |
| Why | already stationary in levels |
| Series read as | percent (forced by --units percent) |
| Order of integration | I(0) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | quarterly |
| History | 36.0 years (1990-01-01 → 2026-01-01, n=145) |

**Strengths**

- beats the AR benchmark for Total CPI inflation, y/y % at h=[6]
- leads CPI-trim, y/y % by 1 periods (|ρ|=0.32)
- beats the AR benchmark for Monthly real GDP by industry, y/y % at h=[3]
- beats the AR benchmark for Unemployment rate (SA) at h=[6, 12]
- leads Target for the overnight rate by 3 periods (|ρ|=0.59)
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
| Total CPI inflation, y/y % | no — ρ=0.53 at lead 0 | yes — best ratio 0.899 (h=[6]) | yes — p=0.0011 at lag 3 | **PASS** |
| CPI-trim, y/y % | yes — ρ=0.32 at lead 1 | no — best ratio 1.017 | yes — p=0.0021 at lag 10 | **PASS** |
| Monthly real GDP by industry, y/y % | no — ρ=0.66 at lead 0 | yes — best ratio 0.986 (h=[3]) | yes — p=0.0000 at lag 2 | PASS (marginal) |
| Unemployment rate (SA) | no — ρ=-0.72 at lead 0 | yes — best ratio 0.939 (h=[6, 12]) | yes — p=0.0000 at lag 2 | **PASS** |
| Target for the overnight rate | yes — ρ=0.59 at lead 3 | yes — best ratio 0.958 (h=[1, 3]) | yes — p=0.0003 at lag 1 | **PASS** |

Passed 5 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** Actual minus potential output as a percent of potential, the Bank's staff estimate as published in the latest Monetary Policy Report. Quarterly, revised back to 1981 at every MPR.

**Channel.** The Bank's own summary of excess demand or slack: a positive gap means demand outruns capacity and firms raise prices and wages; a negative gap means the reverse. It is the state variable in the Bank's reaction function.

**Typical lead.** Slack feeds into core inflation over 2 to 6 quarters; policy responds within one or two decisions.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected +, observed -: contradicts)

- A rise in the variable is followed by a lower target 6 quarters later (HAC t = -2.08, p = 0.038). **Counter-intuitive:** theory expects a positive sign (excess demand lets firms raise prices (the Phillips curve in output-gap form)). The usual explanation: headline is dominated by energy, which follows the global cycle, so the link is weaker than to core. Expect a Q&A question on this.
- The correlation peaks in the same period (ρ = 0.53): the variable moves with the target, which helps nowcast it more than forecast it.
- The 5-year rolling correlation moves between 0.002 and 0.897 (latest 0.791) without changing sign: the direction is stable, the strength is not.

**CPI-trim, y/y %** (expected +, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.203 at h=1), so the data say nothing reliable about direction. Theory expects a positive sign: core inflation responds to domestic excess demand.
- The correlation peaks with the variable 1 quarter ahead (ρ = 0.32), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.469 and 0.887 (latest 0.871) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected ?, observed -: ambiguous)

- A rise in the variable is followed by a lower target 3 quarters later (HAC t = -3.38, p = 0.001). Theory is ambiguous here: a positive gap means growth has run above potential (positive momentum) but gaps close, so growth tends to slow afterwards (negative). The data side with the negative channel over this sample.
- The correlation peaks in the same period (ρ = 0.66): the variable moves with the target, which helps nowcast it more than forecast it.
- The 5-year rolling correlation swings between -0.108 and 0.972 (latest -0.044) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected -, observed +: contradicts)

- A rise in the variable is followed by a higher target 12 quarters later (HAC t = 2.24, p = 0.025). **Counter-intuitive:** theory expects a negative sign (excess demand draws down slack and unemployment (Okun's law)). Check for a common driver or the policy reaction function before relying on it. Expect a Q&A question on this.
- The correlation peaks in the same period (ρ = -0.72): the variable moves with the target, which helps nowcast it more than forecast it.
- The 5-year rolling correlation swings between -0.97 and 0.214 (latest -0.898) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 1 quarter later (HAC t = 2.25, p = 0.024), which is the sign theory expects: the Bank raises the policy rate when the economy runs above capacity.
- The correlation peaks with the variable 3 quarters ahead (ρ = 0.59), so it moves early enough to help a forecast.
- The 5-year rolling correlation moves between 0.101 and 0.918 (latest 0.101) without changing sign: the direction is stable, the strength is not.

### What the diagnostics mean

- In the form it enters the model (level), a shock fades by half in 5.8 quarters (about 1.4 years). That is slow-moving: a shock today still matters well into a 3-year projection, and a VAR will need enough lags to carry it.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 145 |
| Span | 1990-01-01 → 2026-01-01 |
| Frequency | quarterly (median gap 91.5 days) |
| Missing periods | 0 |
| Gaps | 0 |
| Duplicate dates | 0 |
| Longest flat run | 3 |
| Last observation | 2026-01-01 (3.0 periods ago) |
| Publication lag | — |

## 2. Transform choice

Transforms defined for this series: `level`, `diff`, `pct`, `yoy`, `diff2`.

Analysis below uses **`level`** (level).

## 3. Stationarity and order of integration

**I(0)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.0011 | yes | 0.1000 | stationary (both tests agree) |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.035 |
| Trend strength | 0.824 |
| Seasonal dummy F-test p | 0.2061 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.887 |
| Shock half-life | 5.8 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0000 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 145 | -0.032 | 1.493 | -6.000 | 0.200 | 2.500 | -0.86 |
| pre-2020 | 120 | 0.040 | 1.380 | -3.300 | 0.200 | 2.500 | -0.59 |
| 2020-2021 | 8 | -2.163 | 2.207 | -6.000 | -1.850 | 1.300 | -0.21 |
| post-2022 | 17 | 0.459 | 1.099 | -1.300 | 0.000 | 2.100 | 0.14 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

1 observations (0.69%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 2020-04-01 | -6.000 | -4.65 |

CUSUM test on recursive residuals: p = 0.5411 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 2.29 | 0.1054 | no |
| COVID-19 shock | 1.06 | 0.3475 | no |
| 2022 tightening cycle | 0.37 | 0.6910 | no |

**no break detected at the tested dates**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | 0 | 0.532 | 0.532 | 0.0011 | 0.8993 @ h=6 |
| CPI-trim, y/y % | 1 | 0.321 | 0.291 | 0.0021 | 1.0168 @ h=6 |
| Monthly real GDP by industry, y/y % | 0 | 0.658 | 0.658 | 0.0000 | 0.9859 @ h=3 |
| Unemployment rate (SA) | 0 | -0.716 | -0.716 | 0.0000 | 0.9388 @ h=12 |
| Target for the overnight rate | 3 | 0.592 | 0.405 | 0.0003 | 0.9581 @ h=3 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.53 (moves contemporaneously with periods); Granger-causes at lag 3 (p=0.0011); beats the AR benchmark out-of-sample at h=[6]; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at quarterly frequency · 125 overlapping observations (1995-01-01 → 2026-01-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.727 | 0.727 | 0.000 | 0.32 | 1.046 |
| 3 | 0.204 | 0.228 | 0.024 | -1.08 | 1.036 |
| 6 | 0.004 | 0.207 | 0.203 | -2.08 | 0.899 |
| 12 | 0.003 | 0.004 | 0.001 | -0.20 | 1.014 |

Rolling 5-year correlation ranges 0.002 to 0.897 (latest 0.791) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.32 (leads by 1 periods); Granger-causes at lag 10 (p=0.0021); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet CPI_TRIM · aligned at quarterly frequency · 125 overlapping observations (1995-01-01 → 2026-01-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.913 | 0.915 | 0.002 | 1.27 | 1.024 |
| 3 | 0.554 | 0.554 | 0.000 | 0.04 | 1.049 |
| 6 | 0.214 | 0.280 | 0.066 | -0.96 | 1.017 |
| 12 | 0.045 | 0.060 | 0.015 | -0.76 | 1.025 |

Rolling 5-year correlation ranges -0.469 to 0.887 (latest 0.871) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.66 (moves contemporaneously with periods); Granger-causes at lag 2 (p=0.0); beats the AR benchmark out-of-sample at h=[3]; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at quarterly frequency · 113 overlapping observations (1998-01-01 → 2026-01-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.429 | 0.429 | 0.000 | -0.10 | 1.040 |
| 3 | 0.020 | 0.134 | 0.115 | -3.38 | 0.986 |
| 6 | 0.021 | 0.109 | 0.089 | -2.97 | 1.018 |
| 12 | 0.001 | 0.004 | 0.003 | 0.44 | 1.017 |

Rolling 5-year correlation ranges -0.108 to 0.972 (latest -0.044) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.72 (moves contemporaneously with periods); Granger-causes at lag 2 (p=0.0); beats the AR benchmark out-of-sample at h=[6, 12]; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at quarterly frequency · 145 overlapping observations (1990-01-01 → 2026-01-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.815 | 0.817 | 0.002 | -0.63 | 1.029 |
| 3 | 0.568 | 0.570 | 0.002 | 0.61 | 1.019 |
| 6 | 0.296 | 0.321 | 0.025 | 1.25 | 0.995 |
| 12 | 0.150 | 0.230 | 0.080 | 2.24 | 0.939 |

Rolling 5-year correlation ranges -0.97 to 0.214 (latest -0.898) — unstable.


### Target for the overnight rate

peak |ρ| = 0.59 (leads by 3 periods); Granger-causes at lag 1 (p=0.0003); beats the AR benchmark out-of-sample at h=[1, 3]; relationship unstable over time

Source: Valet V39079 · aligned at quarterly frequency · 68 overlapping observations (2009-04-01 → 2026-01-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.935 | 0.947 | 0.012 | 2.25 | 0.961 |
| 3 | 0.616 | 0.695 | 0.079 | 1.78 | 0.958 |
| 6 | 0.158 | 0.238 | 0.080 | 1.26 | 1.026 |
| 12 | 0.000 | 0.144 | 0.144 | -1.82 | — |

Rolling 5-year correlation ranges 0.101 to 0.918 (latest 0.101) — unstable.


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
