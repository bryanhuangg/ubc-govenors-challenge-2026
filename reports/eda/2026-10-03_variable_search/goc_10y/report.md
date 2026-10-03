# EDA — GOC_10Y

*Generated 2026-10-03T10:18:29 · Bank of Canada Valet · BD.CDN.10YR.DQ.YLD*

> The yield on the Government of Canada 10-year benchmark bond. This series represents the prevailing market interest rate for the 10-year Government of Canada bond and is used as a reference for financial market analysis and reporting.

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Target for the overnight rate, Total CPI inflation, y/y %, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 2 clear passes (Total CPI inflation, y/y %; Target for the overnight rate), 3 marginal passes (CPI-trim, y/y %; Monthly real GDP by industry, y/y %; Unemployment rate (SA)).

*Why:* Passes for 5 of 5 target(s). Strongest evidence is for Total CPI inflation, y/y %: it beats the AR benchmark out of sample at h=[1, 3, 6, 12] (best RMSE ratio 0.969, a 3.1% gain); it Granger-causes it (p = 0.0000 at lag 1). Also a clear pass for Target for the overnight rate. Marginal for CPI-trim, y/y %: the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate. Marginal for Monthly real GDP by industry, y/y %: the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate. Marginal for Unemployment rate (SA): the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate.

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
- beats the AR benchmark for Unemployment rate (SA) at h=[1, 3, 12]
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
| Total CPI inflation, y/y % | no — ρ=0.19 at lead 10 | yes — best ratio 0.969 (h=[1, 3, 6, 12]) | yes — p=0.0000 at lag 1 | **PASS** |
| CPI-trim, y/y % | no — ρ=0.17 at lead 6 | yes — best ratio 0.993 (h=[1, 3, 6, 12]) | yes — p=0.0200 at lag 1 | PASS (marginal) |
| Monthly real GDP by industry, y/y % | no — ρ=0.20 at lead 2 | yes — best ratio 0.986 (h=[1, 3, 6, 12]) | yes — p=0.0001 at lag 1 | PASS (marginal) |
| Unemployment rate (SA) | no — ρ=-0.17 at lead 12 | yes — best ratio 0.990 (h=[1, 3, 12]) | yes — p=0.0006 at lag 1 | PASS (marginal) |
| Target for the overnight rate | no — ρ=0.16 at lead 12 | yes — best ratio 0.979 (h=[1, 3, 6, 12]) | yes — p=0.0014 at lag 1 | **PASS** |

Passed 5 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** Yield on the Government of Canada 10-year benchmark bond. Daily from 2001.

**Channel.** Long yields carry long-run inflation expectations, the expected neutral rate and a term premium, and move with US Treasuries more than with the Bank. They set the cost of long-term borrowing. In the variable-swap notebook the 10-year yield replaced the policy rate and did best at long horizons.

**Typical lead.** Long rates lead investment by several quarters; their link to inflation is through expectations over years.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected ?, observed +: ambiguous)

- A rise in the variable is followed by a higher target 1 month later (HAC t = 4.20, p = 0.000). Theory is ambiguous here: higher long-run inflation expectations lift yields (positive), while tighter long-term credit slows demand (negative). The data side with the positive channel over this sample.
- The correlation peaks with the variable 10 months ahead (ρ = 0.19), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.369 and 0.407 (latest 0.195) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected ?, observed +: ambiguous)

- A rise in the variable is followed by a higher target 1 month later (HAC t = 2.40, p = 0.016). Theory is ambiguous here: expectations component (positive) against the tightening effect (negative). The data side with the positive channel over this sample.
- The correlation peaks with the variable 6 months ahead (ρ = 0.17), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.398 and 0.406 (latest 0.148) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected -, observed +: contradicts)

- A rise in the variable is followed by a higher target 12 months later (HAC t = 2.13, p = 0.033). **Counter-intuitive:** theory expects a negative sign (higher long-term borrowing costs slow investment). The usual explanation: long yields rise when global growth prospects improve, and they track US yields more than Canadian conditions. Expect a Q&A question on this.
- The correlation peaks with the variable 2 months ahead (ρ = 0.20), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.299 and 0.301 (latest 0.217) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected +, observed -: contradicts)

- A rise in the variable is followed by a lower target 12 months later (HAC t = -2.98, p = 0.003). **Counter-intuitive:** theory expects a positive sign (tighter long-term credit slows investment and hiring). The usual explanation: yields rise in expansions, when unemployment is still falling. Expect a Q&A question on this.
- The correlation peaks with the variable 12 months ahead (ρ = -0.17), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.225 and 0.242 (latest -0.094) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 12 months later (HAC t = 2.09, p = 0.037), which is the sign theory expects: long yields embed the expected path of policy and the neutral rate.
- The correlation peaks with the variable 12 months ahead (ρ = 0.16), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.273 and 0.249 (latest -0.237) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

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
| `level` | 0.3813 | no | 0.0100 | non-stationary (both tests agree) |
| `diff` | 0.0000 | yes | 0.0970 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.156 |
| Trend strength | 0.977 |
| Seasonal dummy F-test p | 0.0765 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.216 |
| Shock half-life | 0.5 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0170 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 310 | 3.025 | 1.301 | 0.516 | 3.149 | 5.851 | 0.13 |
| pre-2020 | 228 | 3.176 | 1.341 | 1.043 | 3.194 | 5.851 | 0.20 |
| 2020-2021 | 24 | 1.056 | 0.415 | 0.516 | 1.146 | 1.686 | 0.00 |
| post-2022 | 58 | 3.243 | 0.421 | 1.759 | 3.289 | 4.062 | -1.35 |

### `diff`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 309 | -0.005 | 0.172 | -0.626 | -0.010 | 0.572 | -0.00 |
| pre-2020 | 227 | -0.017 | 0.160 | -0.626 | -0.017 | 0.405 | -0.02 |
| 2020-2021 | 24 | -0.006 | 0.187 | -0.476 | 0.009 | 0.397 | 0.01 |
| post-2022 | 58 | 0.043 | 0.204 | -0.477 | 0.092 | 0.572 | -0.24 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

0 observations (0.00%) exceed a robust z-score of 4.0 using median/MAD.

CUSUM test on recursive residuals: p = 0.2600 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 1.14 | 0.3212 | no |
| COVID-19 shock | 2.05 | 0.1301 | no |
| 2022 tightening cycle | 1.28 | 0.2794 | no |

**no break detected at the tested dates**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | 10 | 0.190 | 0.102 | 0.0000 | 0.9689 @ h=1 |
| CPI-trim, y/y % | 6 | 0.170 | 0.107 | 0.0200 | 0.9928 @ h=6 |
| Monthly real GDP by industry, y/y % | 2 | 0.200 | 0.062 | 0.0001 | 0.9856 @ h=1 |
| Unemployment rate (SA) | 12 | -0.169 | -0.066 | 0.0006 | 0.9895 @ h=12 |
| Target for the overnight rate | 12 | 0.155 | -0.024 | 0.0014 | 0.9785 @ h=12 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.19 (leads by 10 periods); Granger-causes at lag 1 (p=0.0); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at monthly frequency · 307 overlapping observations (2001-02-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.890 | 0.897 | 0.007 | 4.20 | 0.969 |
| 3 | 0.656 | 0.660 | 0.004 | 1.67 | 0.997 |
| 6 | 0.372 | 0.381 | 0.009 | 1.79 | 1.000 |
| 12 | 0.045 | 0.062 | 0.016 | 2.43 | 0.994 |

Rolling 5-year correlation ranges -0.369 to 0.407 (latest 0.195) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.17 (leads by 6 periods); Granger-causes at lag 1 (p=0.02); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: Valet CPI_TRIM · aligned at monthly frequency · 307 overlapping observations (2001-02-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.970 | 0.971 | 0.001 | 2.40 | 0.995 |
| 3 | 0.893 | 0.894 | 0.002 | 1.84 | 0.996 |
| 6 | 0.705 | 0.712 | 0.006 | 2.33 | 0.993 |
| 12 | 0.346 | 0.356 | 0.010 | 2.04 | 0.996 |

Rolling 5-year correlation ranges -0.398 to 0.406 (latest 0.148) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.20 (leads by 2 periods); Granger-causes at lag 1 (p=0.0001); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at monthly frequency · 306 overlapping observations (2001-02-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.751 | 0.763 | 0.012 | 1.76 | 0.986 |
| 3 | 0.270 | 0.290 | 0.020 | 2.12 | 0.989 |
| 6 | 0.086 | 0.090 | 0.004 | 1.19 | 1.000 |
| 12 | 0.063 | 0.070 | 0.006 | 2.13 | 0.999 |

Rolling 5-year correlation ranges -0.299 to 0.301 (latest 0.217) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.17 (leads by 12 periods); Granger-causes at lag 1 (p=0.0006); beats the AR benchmark out-of-sample at h=[1, 3, 12]; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at monthly frequency · 307 overlapping observations (2001-02-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.872 | 0.877 | 0.005 | -1.52 | 0.991 |
| 3 | 0.490 | 0.504 | 0.014 | -1.75 | 0.990 |
| 6 | 0.251 | 0.254 | 0.003 | -1.22 | 1.000 |
| 12 | 0.042 | 0.066 | 0.024 | -2.98 | 0.990 |

Rolling 5-year correlation ranges -0.225 to 0.242 (latest -0.094) — unstable.


### Target for the overnight rate

peak |ρ| = 0.16 (leads by 12 periods); Granger-causes at lag 1 (p=0.0014); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: Valet V39079 · aligned at monthly frequency · 211 overlapping observations (2009-04-01 → 2026-10-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.990 | 0.990 | 0.001 | 1.89 | 0.988 |
| 3 | 0.931 | 0.934 | 0.004 | 1.98 | 0.983 |
| 6 | 0.785 | 0.795 | 0.010 | 1.71 | 0.985 |
| 12 | 0.433 | 0.465 | 0.032 | 2.09 | 0.979 |

Rolling 5-year correlation ranges -0.273 to 0.249 (latest -0.237) — unstable.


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
