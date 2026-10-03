# EDA — MKT_1Y3Y

*Generated 2026-10-03T10:18:57 · Bank of Canada Valet · CDN.AVG.1YTO3Y.AVG*

> The average yield of Government of Canada marketable bonds with maturities between 1 and 3 years.

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Target for the overnight rate, Total CPI inflation, y/y %, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 3 clear passes (Total CPI inflation, y/y %; Unemployment rate (SA); Target for the overnight rate), 2 marginal passes (CPI-trim, y/y %; Monthly real GDP by industry, y/y %).

*Why:* Passes for 5 of 5 target(s). Strongest evidence is for Total CPI inflation, y/y %: it leads it by 2 months with |ρ| = 0.32, above the 0.3 floor; it beats the AR benchmark out of sample at h=[1, 3, 6, 12] (best RMSE ratio 0.962, a 3.8% gain); it Granger-causes it (p = 0.0000 at lag 1). Also a clear pass for Unemployment rate (SA); Target for the overnight rate. Marginal for CPI-trim, y/y %: the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate. Marginal for Monthly real GDP by industry, y/y %: the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate.

|  |  |
|---|---|
| Enter the model as | `diff` — first difference |
| Why | already expressed as a rate and I(1) in levels; the first difference is the change in percentage points, which is how the Bank discusses it |
| Series read as | percent (forced by --units percent) |
| Order of integration | I(1) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | monthly |
| History | 25.7 years (2001-01-01 → 2026-10-01, n=310) |

**Strengths**

- leads Total CPI inflation, y/y % by 2 periods (|ρ|=0.32)
- beats the AR benchmark for Total CPI inflation, y/y % at h=[1, 3, 6, 12]
- beats the AR benchmark for CPI-trim, y/y % at h=[1, 3, 6, 12]
- beats the AR benchmark for Monthly real GDP by industry, y/y % at h=[1, 3, 6, 12]
- beats the AR benchmark for Unemployment rate (SA) at h=[1, 3, 6, 12]
- beats the AR benchmark for Target for the overnight rate at h=[1, 3, 6, 12]

**Red flags**

- 2.6% of observations are outliers

### How this verdict was reached

A variable passes for a target when ANY of the three tests below holds. Passing at least one target gives KEEP, passing none gives WEAK, and a correlation above 0.9 with something already on the shortlist downgrades KEEP to KEEP ONE.

| Test | Passes when | Threshold set in |
|---|---|---|
| Leads the target | peak \|correlation\| >= 0.3 at a positive lead | config.LEAD_CORR |
| Beats the AR benchmark | out-of-sample RMSE ratio < 1.0 at one or more horizons | relationships.oos_gain (fixed at 1.0) |
| Granger causality | lowest p-value across the tested lags < 0.05 | relationships.granger (fixed at 0.05) |

| Target | Leads | Beats AR benchmark | Granger | Result |
|---|---|---|---|---|
| Total CPI inflation, y/y % | yes — ρ=0.32 at lead 2 | yes — best ratio 0.962 (h=[1, 3, 6, 12]) | yes — p=0.0000 at lag 1 | **PASS** |
| CPI-trim, y/y % | no — ρ=0.21 at lead 6 | yes — best ratio 0.991 (h=[1, 3, 6, 12]) | yes — p=0.0078 at lag 1 | PASS (marginal) |
| Monthly real GDP by industry, y/y % | no — ρ=0.28 at lead 1 | yes — best ratio 0.985 (h=[1, 3, 6, 12]) | yes — p=0.0006 at lag 1 | PASS (marginal) |
| Unemployment rate (SA) | no — ρ=-0.28 at lead 3 | yes — best ratio 0.972 (h=[1, 3, 6, 12]) | yes — p=0.0000 at lag 1 | **PASS** |
| Target for the overnight rate | no — ρ=0.26 at lead 12 | yes — best ratio 0.894 (h=[1, 3, 6, 12]) | yes — p=0.0000 at lag 1 | **PASS** |

Passed 5 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** Average yield of all outstanding Government of Canada marketable bonds with 1 to 3 years to maturity. Daily from 2001.

**Channel.** A broader, smoother version of the 2-year benchmark: the market's expected policy path over the next two to three years, which transmits to short-term business and consumer lending.

**Typical lead.** Leads the policy rate by 1 to 3 quarters; effects on demand and inflation take 4 to 8 quarters.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected ?, observed +: ambiguous)

- A rise in the variable is followed by a higher target 1 month later (HAC t = 4.39, p = 0.000). Theory is ambiguous here: expected inflation lifts yields (positive) while tighter credit lowers inflation later (negative). The data side with the positive channel over this sample.
- The correlation peaks with the variable 2 months ahead (ρ = 0.32), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.222 and 0.66 (latest 0.484) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected ?, observed +: ambiguous)

- A rise in the variable is followed by a higher target 1 month later (HAC t = 2.45, p = 0.014). Theory is ambiguous here: expected-inflation component (positive) against the tightening effect (negative). The data side with the positive channel over this sample.
- The correlation peaks with the variable 6 months ahead (ρ = 0.21), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.459 and 0.634 (latest 0.408) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected -, observed +: contradicts)

- A rise in the variable is followed by a higher target 3 months later (HAC t = 2.51, p = 0.012). **Counter-intuitive:** theory expects a negative sign (higher short-term borrowing costs slow spending). The usual explanation: yields rise when growth prospects improve. Expect a Q&A question on this.
- The correlation peaks with the variable 1 month ahead (ρ = 0.28), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.241 and 0.58 (latest 0.41) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected +, observed -: contradicts)

- A rise in the variable is followed by a lower target 12 months later (HAC t = -3.42, p = 0.001). **Counter-intuitive:** theory expects a positive sign (tighter financial conditions slow hiring over the following year). The usual explanation: yields rise in expansions, when unemployment is still falling. Expect a Q&A question on this.
- The correlation peaks with the variable 3 months ahead (ρ = -0.28), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.365 and 0.376 (latest -0.339) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 1 month later (HAC t = 4.08, p = 0.000), which is the sign theory expects: it prices the policy path the Bank then delivers.
- The correlation peaks with the variable 12 months ahead (ρ = 0.26), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.419 and 0.245 (latest -0.398) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (first difference), a shock fades by half in 0.7 months. That is fast: period-to-period moves are mostly noise, and the information is in the cumulated change, not the latest print.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 310 |
| Span | 2001-01-01 → 2026-10-01 |
| Frequency | monthly (median gap 31.0 days) |
| Missing periods | 0 |
| Gaps | 0 |
| Duplicate dates | 0 |
| Longest flat run | 0 |
| Last observation | 2026-10-01 (0.1 periods ago) |
| Publication lag | — |

## 2. Transform choice

Transforms defined for this series: `level`, `log`, `diff`, `log_diff`, `pct`, `saar`, `yoy`, `diff2`.

Analysis below uses **`diff`** (first difference).

## 3. Stationarity and order of integration

**I(1)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.1674 | no | 0.0122 | non-stationary (both tests agree) |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.116 |
| Trend strength | 0.960 |
| Seasonal dummy F-test p | 0.1916 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.362 |
| Shock half-life | 0.7 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0000 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 310 | 2.248 | 1.341 | 0.165 | 1.945 | 5.034 | 0.24 |
| pre-2020 | 228 | 2.172 | 1.281 | 0.398 | 1.687 | 5.034 | 0.47 |
| 2020-2021 | 24 | 0.480 | 0.393 | 0.165 | 0.295 | 1.614 | 1.79 |
| post-2022 | 58 | 3.280 | 0.849 | 1.146 | 3.136 | 4.808 | -0.09 |

### `diff`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 309 | -0.006 | 0.190 | -0.803 | 0.002 | 0.650 | -0.29 |
| pre-2020 | 227 | -0.015 | 0.178 | -0.603 | -0.001 | 0.650 | -0.35 |
| 2020-2021 | 24 | -0.031 | 0.199 | -0.803 | -0.008 | 0.276 | -2.36 |
| post-2022 | 58 | 0.040 | 0.228 | -0.453 | 0.050 | 0.614 | 0.14 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

8 observations (2.59%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 2020-03-01 | -0.803 | -6.43 |
| 2002-03-01 | 0.650 | 5.18 |
| 2022-04-01 | 0.614 | 4.89 |
| 2001-09-01 | -0.603 | -4.84 |
| 2001-10-01 | -0.541 | -4.34 |
| 2008-12-01 | -0.534 | -4.29 |
| 2023-06-01 | 0.535 | 4.26 |
| 2022-06-01 | 0.516 | 4.11 |

CUSUM test on recursive residuals: p = 0.5981 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 0.38 | 0.6822 | no |
| COVID-19 shock | 1.44 | 0.2397 | no |
| 2022 tightening cycle | 0.91 | 0.4018 | no |

**no break detected at the tested dates**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | 2 | 0.321 | 0.232 | 0.0000 | 0.9624 @ h=1 |
| CPI-trim, y/y % | 6 | 0.211 | 0.153 | 0.0078 | 0.9909 @ h=6 |
| Monthly real GDP by industry, y/y % | 1 | 0.276 | 0.208 | 0.0006 | 0.9853 @ h=1 |
| Unemployment rate (SA) | 3 | -0.278 | -0.135 | 0.0000 | 0.972 @ h=3 |
| Target for the overnight rate | 12 | 0.264 | -0.090 | 0.0000 | 0.8936 @ h=3 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.32 (leads by 2 periods); Granger-causes at lag 1 (p=0.0); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at monthly frequency · 307 overlapping observations (2001-02-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.890 | 0.898 | 0.009 | 4.39 | 0.962 |
| 3 | 0.656 | 0.666 | 0.010 | 2.39 | 0.985 |
| 6 | 0.372 | 0.388 | 0.016 | 2.14 | 0.988 |
| 12 | 0.045 | 0.060 | 0.014 | 2.47 | 0.994 |

Rolling 5-year correlation ranges -0.222 to 0.66 (latest 0.484) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.21 (leads by 6 periods); Granger-causes at lag 1 (p=0.0078); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: Valet CPI_TRIM · aligned at monthly frequency · 307 overlapping observations (2001-02-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.970 | 0.971 | 0.001 | 2.45 | 0.993 |
| 3 | 0.893 | 0.895 | 0.002 | 2.21 | 0.992 |
| 6 | 0.705 | 0.712 | 0.007 | 2.15 | 0.991 |
| 12 | 0.346 | 0.353 | 0.007 | 1.60 | 0.997 |

Rolling 5-year correlation ranges -0.459 to 0.634 (latest 0.408) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.28 (leads by 1 periods); Granger-causes at lag 1 (p=0.0006); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at monthly frequency · 306 overlapping observations (2001-02-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.751 | 0.761 | 0.010 | 1.76 | 0.985 |
| 3 | 0.270 | 0.287 | 0.018 | 2.51 | 0.988 |
| 6 | 0.086 | 0.098 | 0.012 | 1.90 | 0.994 |
| 12 | 0.063 | 0.071 | 0.008 | 1.61 | 0.999 |

Rolling 5-year correlation ranges -0.241 to 0.58 (latest 0.41) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.28 (leads by 3 periods); Granger-causes at lag 1 (p=0.0); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at monthly frequency · 307 overlapping observations (2001-02-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.872 | 0.883 | 0.011 | -1.70 | 0.977 |
| 3 | 0.490 | 0.524 | 0.034 | -2.50 | 0.972 |
| 6 | 0.251 | 0.272 | 0.021 | -2.57 | 0.987 |
| 12 | 0.042 | 0.089 | 0.048 | -3.42 | 0.977 |

Rolling 5-year correlation ranges -0.365 to 0.376 (latest -0.339) — unstable.


### Target for the overnight rate

peak |ρ| = 0.26 (leads by 12 periods); Granger-causes at lag 1 (p=0.0); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: Valet V39079 · aligned at monthly frequency · 211 overlapping observations (2009-04-01 → 2026-10-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.990 | 0.992 | 0.002 | 4.08 | 0.899 |
| 3 | 0.931 | 0.946 | 0.015 | 3.59 | 0.894 |
| 6 | 0.785 | 0.830 | 0.045 | 2.73 | 0.897 |
| 12 | 0.433 | 0.544 | 0.112 | 2.50 | 0.905 |

Rolling 5-year correlation ranges -0.419 to 0.245 (latest -0.398) — unstable.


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
