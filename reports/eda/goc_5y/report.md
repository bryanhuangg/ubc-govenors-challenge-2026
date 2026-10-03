# EDA — GOC_5Y

*Generated 2026-10-03T10:18:12 · Bank of Canada Valet · BD.CDN.5YR.DQ.YLD*

> The yield on the Government of Canada 5-year benchmark bond. This series reports the prevailing yield for the 5-year maturity point on the Canadian government bond yield curve.

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Target for the overnight rate, Total CPI inflation, y/y %, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 2 clear passes (Total CPI inflation, y/y %; Target for the overnight rate), 3 marginal passes (CPI-trim, y/y %; Monthly real GDP by industry, y/y %; Unemployment rate (SA)).

*Why:* Passes for 5 of 5 target(s). Strongest evidence is for Target for the overnight rate: it beats the AR benchmark out of sample at h=[1, 3, 6, 12] (best RMSE ratio 0.962, a 3.8% gain); it Granger-causes it (p = 0.0000 at lag 1). Also a clear pass for Total CPI inflation, y/y %. Marginal for CPI-trim, y/y %: the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate. Marginal for Monthly real GDP by industry, y/y %: the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate. Marginal for Unemployment rate (SA): the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate.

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

- beats the AR benchmark for Total CPI inflation, y/y % at h=[1, 3, 6, 12]
- beats the AR benchmark for CPI-trim, y/y % at h=[1, 3, 6, 12]
- beats the AR benchmark for Monthly real GDP by industry, y/y % at h=[1, 3, 6, 12]
- beats the AR benchmark for Unemployment rate (SA) at h=[1, 3, 6, 12]
- beats the AR benchmark for Target for the overnight rate at h=[1, 3, 6, 12]

### How this verdict was reached

A variable passes for a target when ANY of the three tests below holds. Passing at least one target gives KEEP, passing none gives WEAK, and a correlation above 0.9 with something already on the shortlist downgrades KEEP to KEEP ONE.

| Test | Passes when | Threshold set in |
|---|---|---|
| Leads the target | peak \|correlation\| >= 0.3 at a positive lead | config.LEAD_CORR |
| Beats the AR benchmark | out-of-sample RMSE ratio < 1.0 at one or more horizons | relationships.oos_gain (fixed at 1.0) |
| Granger causality | lowest p-value across the tested lags < 0.05 | relationships.granger (fixed at 0.05) |

| Target | Leads | Beats AR benchmark | Granger | Result |
|---|---|---|---|---|
| Total CPI inflation, y/y % | no — ρ=0.21 at lead 9 | yes — best ratio 0.969 (h=[1, 3, 6, 12]) | yes — p=0.0000 at lag 1 | **PASS** |
| CPI-trim, y/y % | no — ρ=0.17 at lead 6 | yes — best ratio 0.992 (h=[1, 3, 6, 12]) | yes — p=0.0168 at lag 1 | PASS (marginal) |
| Monthly real GDP by industry, y/y % | no — ρ=0.21 at lead 2 | yes — best ratio 0.987 (h=[1, 3, 6, 12]) | yes — p=0.0004 at lag 1 | PASS (marginal) |
| Unemployment rate (SA) | no — ρ=-0.20 at lead 3 | yes — best ratio 0.984 (h=[1, 3, 6, 12]) | yes — p=0.0001 at lag 1 | PASS (marginal) |
| Target for the overnight rate | no — ρ=0.17 at lead 12 | yes — best ratio 0.962 (h=[1, 3, 6, 12]) | yes — p=0.0000 at lag 1 | **PASS** |

Passed 5 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** Yield on the Government of Canada 5-year benchmark bond. Daily from 2001.

**Channel.** The 5-year yield is the reference rate for Canada's most common mortgage term, so it is the most direct link from policy expectations to housing and household spending. It mixes expected policy, expected inflation and a term premium.

**Typical lead.** Housing responds within 2 to 4 quarters; inflation a year or more later.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected ?, observed +: ambiguous)

- A rise in the variable is followed by a higher target 1 month later (HAC t = 4.06, p = 0.000). Theory is ambiguous here: expected inflation lifts yields (positive) while costlier mortgages slow demand and inflation later (negative). The data side with the positive channel over this sample.
- The correlation peaks with the variable 9 months ahead (ρ = 0.21), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.298 and 0.481 (latest 0.269) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected ?, observed +: ambiguous)

- A rise in the variable is followed by a higher target 1 month later (HAC t = 2.38, p = 0.017). Theory is ambiguous here: expected-inflation component (positive) against the tightening effect on shelter and demand (negative). The data side with the positive channel over this sample.
- The correlation peaks with the variable 6 months ahead (ρ = 0.17), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.304 and 0.456 (latest 0.208) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected -, observed +: contradicts)

- A rise in the variable is followed by a higher target 3 months later (HAC t = 2.19, p = 0.028). **Counter-intuitive:** theory expects a negative sign (the 5-year mortgage rate is the main channel from rates to housing and consumption). The usual explanation: yields rise when growth prospects improve. Expect a Q&A question on this.
- The correlation peaks with the variable 2 months ahead (ρ = 0.21), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.281 and 0.414 (latest 0.287) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected +, observed -: contradicts)

- A rise in the variable is followed by a lower target 12 months later (HAC t = -3.25, p = 0.001). **Counter-intuitive:** theory expects a positive sign (tighter financial conditions slow hiring over the following year). The usual explanation: yields rise in expansions, when unemployment is still falling. Expect a Q&A question on this.
- The correlation peaks with the variable 3 months ahead (ρ = -0.20), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.285 and 0.313 (latest -0.152) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 3 months later (HAC t = 2.46, p = 0.014), which is the sign theory expects: it embeds the expected policy path, which the Bank then delivers.
- The correlation peaks with the variable 12 months ahead (ρ = 0.17), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.339 and 0.311 (latest -0.305) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (first difference), a shock fades by half in 0.5 months. That is fast: period-to-period moves are mostly noise, and the information is in the cumulated change, not the latest print.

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
| `level` | 0.2075 | no | 0.0100 | non-stationary (both tests agree) |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.141 |
| Trend strength | 0.966 |
| Seasonal dummy F-test p | 0.2375 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.265 |
| Shock half-life | 0.5 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0014 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 310 | 2.597 | 1.297 | 0.348 | 2.648 | 5.455 | 0.10 |
| pre-2020 | 228 | 2.655 | 1.337 | 0.595 | 2.438 | 5.455 | 0.25 |
| 2020-2021 | 24 | 0.769 | 0.382 | 0.348 | 0.778 | 1.505 | 0.52 |
| post-2022 | 58 | 3.126 | 0.497 | 1.577 | 3.074 | 4.229 | -0.58 |

### `diff`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 309 | -0.005 | 0.189 | -0.644 | -0.008 | 0.637 | -0.16 |
| pre-2020 | 227 | -0.016 | 0.180 | -0.644 | -0.014 | 0.476 | -0.27 |
| 2020-2021 | 24 | -0.013 | 0.190 | -0.582 | -0.011 | 0.375 | -0.52 |
| post-2022 | 58 | 0.040 | 0.218 | -0.469 | 0.074 | 0.637 | -0.03 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

0 observations (0.00%) exceed a robust z-score of 4.0 using median/MAD.

CUSUM test on recursive residuals: p = 0.4663 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 0.39 | 0.6781 | no |
| COVID-19 shock | 1.18 | 0.3099 | no |
| 2022 tightening cycle | 0.82 | 0.4403 | no |

**no break detected at the tested dates**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | 9 | 0.208 | 0.128 | 0.0000 | 0.9688 @ h=1 |
| CPI-trim, y/y % | 6 | 0.170 | 0.107 | 0.0168 | 0.9922 @ h=6 |
| Monthly real GDP by industry, y/y % | 2 | 0.208 | 0.106 | 0.0004 | 0.9868 @ h=1 |
| Unemployment rate (SA) | 3 | -0.201 | -0.082 | 0.0001 | 0.9842 @ h=3 |
| Target for the overnight rate | 12 | 0.172 | -0.060 | 0.0000 | 0.9623 @ h=12 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.21 (leads by 9 periods); Granger-causes at lag 1 (p=0.0); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at monthly frequency · 307 overlapping observations (2001-02-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.890 | 0.897 | 0.007 | 4.06 | 0.969 |
| 3 | 0.656 | 0.662 | 0.006 | 1.82 | 0.994 |
| 6 | 0.372 | 0.382 | 0.010 | 1.80 | 0.998 |
| 12 | 0.045 | 0.062 | 0.017 | 2.47 | 0.994 |

Rolling 5-year correlation ranges -0.298 to 0.481 (latest 0.269) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.17 (leads by 6 periods); Granger-causes at lag 1 (p=0.0168); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: Valet CPI_TRIM · aligned at monthly frequency · 307 overlapping observations (2001-02-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.970 | 0.971 | 0.001 | 2.38 | 0.995 |
| 3 | 0.893 | 0.894 | 0.002 | 1.76 | 0.997 |
| 6 | 0.705 | 0.712 | 0.006 | 2.18 | 0.992 |
| 12 | 0.346 | 0.356 | 0.010 | 2.02 | 0.995 |

Rolling 5-year correlation ranges -0.304 to 0.456 (latest 0.208) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.21 (leads by 2 periods); Granger-causes at lag 1 (p=0.0004); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at monthly frequency · 306 overlapping observations (2001-02-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.751 | 0.761 | 0.010 | 1.78 | 0.987 |
| 3 | 0.270 | 0.286 | 0.016 | 2.19 | 0.990 |
| 6 | 0.086 | 0.092 | 0.006 | 1.46 | 0.998 |
| 12 | 0.063 | 0.071 | 0.008 | 2.01 | 0.999 |

Rolling 5-year correlation ranges -0.281 to 0.414 (latest 0.287) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.20 (leads by 3 periods); Granger-causes at lag 1 (p=0.0001); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at monthly frequency · 307 overlapping observations (2001-02-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.872 | 0.878 | 0.006 | -1.56 | 0.988 |
| 3 | 0.490 | 0.511 | 0.021 | -2.06 | 0.984 |
| 6 | 0.251 | 0.259 | 0.008 | -1.77 | 0.997 |
| 12 | 0.042 | 0.074 | 0.033 | -3.25 | 0.985 |

Rolling 5-year correlation ranges -0.285 to 0.313 (latest -0.152) — unstable.


### Target for the overnight rate

peak |ρ| = 0.17 (leads by 12 periods); Granger-causes at lag 1 (p=0.0); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: Valet V39079 · aligned at monthly frequency · 211 overlapping observations (2009-04-01 → 2026-10-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.990 | 0.991 | 0.001 | 2.41 | 0.973 |
| 3 | 0.931 | 0.936 | 0.006 | 2.46 | 0.967 |
| 6 | 0.785 | 0.801 | 0.016 | 2.07 | 0.969 |
| 12 | 0.433 | 0.482 | 0.049 | 2.24 | 0.962 |

Rolling 5-year correlation ranges -0.339 to 0.311 (latest -0.305) — unstable.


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
