# EDA — INFEXP_BOND

*Generated 2026-10-03T10:26:59 · Bank of Canada Valet · INDINF_INFEXP_BOND_Q*

> Expectations implicit in real/nominal bond spread

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Target for the overnight rate, Total CPI inflation, y/y %, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 4 clear passes (Total CPI inflation, y/y %; CPI-trim, y/y %; Monthly real GDP by industry, y/y %; Unemployment rate (SA)), 1 marginal pass (Target for the overnight rate).

*Why:* Passes for 5 of 5 target(s). Strongest evidence is for Total CPI inflation, y/y %: it beats the AR benchmark out of sample at h=[1, 3, 6, 12] (best RMSE ratio 0.964, a 3.6% gain); it Granger-causes it (p = 0.0145 at lag 2). Also a clear pass for CPI-trim, y/y %; Monthly real GDP by industry, y/y %; Unemployment rate (SA). Marginal for Target for the overnight rate: the pass rests only on an RMSE gain under 2%, so it would not survive a stricter gate.

|  |  |
|---|---|
| Enter the model as | `diff` — first difference |
| Why | already expressed as a rate and I(1) in levels; the first difference is the change in percentage points, which is how the Bank discusses it |
| Series read as | percent (forced by --units percent) |
| Order of integration | I(1) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | quarterly |
| History | 34.5 years (1991-10-01 → 2026-04-01, n=139) |

**Strengths**

- beats the AR benchmark for Total CPI inflation, y/y % at h=[1, 3, 6, 12]
- beats the AR benchmark for CPI-trim, y/y % at h=[3, 6]
- beats the AR benchmark for Monthly real GDP by industry, y/y % at h=[1, 3]
- beats the AR benchmark for Unemployment rate (SA) at h=[1, 3, 6]
- beats the AR benchmark for Target for the overnight rate at h=[6]

### How this verdict was reached

A variable passes for a target when ANY of the three tests below holds. Passing at least one target gives KEEP, passing none gives WEAK, and a correlation above 0.9 with something already on the shortlist downgrades KEEP to KEEP ONE.

| Test | Passes when | Threshold set in |
|---|---|---|
| Leads the target | peak \|correlation\| >= 0.3 at a positive lead | config.LEAD_CORR |
| Beats the AR benchmark | out-of-sample RMSE ratio < 1.0 at one or more horizons | relationships.oos_gain (fixed at 1.0) |
| Granger causality | lowest p-value across the tested lags < 0.05 | relationships.granger (fixed at 0.05) |

| Target | Leads | Beats AR benchmark | Granger | Result |
|---|---|---|---|---|
| Total CPI inflation, y/y % | no — ρ=0.28 at lead 3 | yes — best ratio 0.964 (h=[1, 3, 6, 12]) | yes — p=0.0145 at lag 2 | **PASS** |
| CPI-trim, y/y % | no — ρ=0.26 at lead 6 | yes — best ratio 0.972 (h=[3, 6]) | no — p=0.0584 at lag 12 | **PASS** |
| Monthly real GDP by industry, y/y % | no — ρ=0.28 at lead 2 | yes — best ratio 0.971 (h=[1, 3]) | yes — p=0.0154 at lag 2 | **PASS** |
| Unemployment rate (SA) | no — ρ=-0.28 at lead -12 | yes — best ratio 0.979 (h=[1, 3, 6]) | no — p=0.0581 at lag 1 | **PASS** |
| Target for the overnight rate | no — ρ=0.27 at lead -9 | yes — best ratio 0.993 (h=[6]) | no — p=0.0613 at lag 8 | PASS (marginal) |

Passed 5 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** Expected inflation implied by the spread between nominal and Real Return Bond yields, quarterly from 1991.

**Channel.** Expectations shape wage demands and price setting, so a rise in expected inflation becomes actual inflation unless the Bank leans against it. The bond measure is long-horizon and includes a liquidity premium, so it moves less than surveys.

**Typical lead.** Expectations feed into prices over 2 to 8 quarters; the Bank responds to a drift within a few decisions.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 3 quarters later (HAC t = 3.35, p = 0.001), which is the sign theory expects: higher expected inflation is built into prices and wages.
- The correlation peaks with the variable 3 quarters ahead (ρ = 0.28), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.461 and 0.496 (latest -0.038) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 3 quarters later (HAC t = 2.64, p = 0.008), which is the sign theory expects: expectations anchor the persistent part of inflation that core measures.
- The correlation peaks with the variable 6 quarters ahead (ρ = 0.26), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.493 and 0.485 (latest -0.101) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected ?, observed +: ambiguous)

- A rise in the variable is followed by a higher target 3 quarters later (HAC t = 2.57, p = 0.010). Theory is ambiguous here: higher expected inflation can mean expected demand strength (positive) or a looming tightening (negative). The data side with the positive channel over this sample.
- The correlation peaks with the variable 2 quarters ahead (ρ = 0.28), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.641 and 0.514 (latest -0.072) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected ?, observed -: ambiguous)

- A rise in the variable is followed by a lower target 1 quarter later (HAC t = -3.29, p = 0.001). Theory is ambiguous here: demand strength (negative) against the tightening it invites (positive). The data side with the negative channel over this sample.
- The correlation peaks with the target 12 quarters ahead (ρ = -0.28): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.578 and 0.679 (latest 0.195) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.053 at h=6), so the data say nothing reliable about direction. Theory expects a positive sign: the Bank tightens when expectations drift above target.
- The correlation peaks with the target 9 quarters ahead (ρ = 0.27): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.522 and 0.317 (latest -0.091) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (first difference), a shock fades by half in 0.5 quarters. That is fast: period-to-period moves are mostly noise, and the information is in the cumulated change, not the latest print.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 139 |
| Span | 1991-10-01 → 2026-04-01 |
| Frequency | quarterly (median gap 91.5 days) |
| Missing periods | 0 |
| Gaps | 0 |
| Duplicate dates | 0 |
| Longest flat run | 3 |
| Last observation | 2026-04-01 (2.0 periods ago) |
| Publication lag | — |

## 2. Transform choice

Transforms defined for this series: `level`, `log`, `diff`, `log_diff`, `pct`, `saar`, `yoy`, `diff2`.

Analysis below uses **`diff`** (first difference).

## 3. Stationarity and order of integration

**I(1)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.0229 | yes | 0.0100 | conflicting (ADF says stationary, KPSS disagrees) — likely trend-stationary or near-unit-root |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.0417 | conflicting (ADF says stationary, KPSS disagrees) — likely trend-stationary or near-unit-root |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.063 |
| Trend strength | 0.947 |
| Seasonal dummy F-test p | 0.0597 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.242 |
| Shock half-life | 0.5 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.1663 |
| Serially correlated | no |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 139 | 2.250 | 0.769 | 1.000 | 2.000 | 4.600 | 1.27 |
| pre-2020 | 113 | 2.369 | 0.798 | 1.200 | 2.200 | 4.600 | 1.07 |
| 2020-2021 | 8 | 1.488 | 0.314 | 1.000 | 1.600 | 1.800 | -0.41 |
| post-2022 | 18 | 1.844 | 0.125 | 1.700 | 1.800 | 2.100 | 0.41 |

### `diff`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 138 | -0.018 | 0.200 | -0.900 | 0.000 | 0.500 | -0.83 |
| pre-2020 | 112 | -0.029 | 0.213 | -0.900 | 0.000 | 0.500 | -0.72 |
| 2020-2021 | 8 | 0.062 | 0.177 | -0.200 | 0.100 | 0.300 | -0.22 |
| post-2022 | 18 | 0.017 | 0.079 | -0.200 | 0.000 | 0.100 | -1.04 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

2 observations (1.45%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 1992-07-01 | -0.900 | -6.07 |
| 2008-10-01 | -0.800 | -5.40 |

CUSUM test on recursive residuals: p = 0.3119 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 0.25 | 0.7798 | no |
| COVID-19 shock | 0.72 | 0.4866 | no |
| 2022 tightening cycle | 0.38 | 0.6846 | no |

**no break detected at the tested dates**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | 3 | 0.278 | 0.032 | 0.0145 | 0.9642 @ h=6 |
| CPI-trim, y/y % | 6 | 0.264 | 0.032 | 0.0584 | 0.9718 @ h=6 |
| Monthly real GDP by industry, y/y % | 2 | 0.283 | 0.026 | 0.0154 | 0.9711 @ h=3 |
| Unemployment rate (SA) | -12 | -0.275 | -0.085 | 0.0581 | 0.9787 @ h=6 |
| Target for the overnight rate | -9 | 0.266 | -0.099 | 0.0613 | 0.9932 @ h=6 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.28 (leads by 3 periods); Granger-causes at lag 2 (p=0.0145); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at quarterly frequency · 126 overlapping observations (1995-01-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.728 | 0.738 | 0.010 | 2.67 | 0.991 |
| 3 | 0.204 | 0.275 | 0.070 | 3.35 | 0.972 |
| 6 | 0.004 | 0.081 | 0.076 | 2.25 | 0.964 |
| 12 | 0.003 | 0.007 | 0.004 | -0.89 | 1.000 |

Rolling 5-year correlation ranges -0.461 to 0.496 (latest -0.038) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.26 (leads by 6 periods); no Granger causality (best p=0.0584); beats the AR benchmark out-of-sample at h=[3, 6]; relationship unstable over time

Source: Valet CPI_TRIM · aligned at quarterly frequency · 126 overlapping observations (1995-01-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.913 | 0.914 | 0.002 | 1.64 | 1.002 |
| 3 | 0.554 | 0.579 | 0.025 | 2.64 | 0.984 |
| 6 | 0.214 | 0.278 | 0.063 | 2.13 | 0.972 |
| 12 | 0.045 | 0.051 | 0.005 | 0.87 | 1.010 |

Rolling 5-year correlation ranges -0.493 to 0.485 (latest -0.101) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.28 (leads by 2 periods); Granger-causes at lag 2 (p=0.0154); beats the AR benchmark out-of-sample at h=[1, 3]; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at quarterly frequency · 114 overlapping observations (1998-01-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.429 | 0.456 | 0.027 | 2.33 | 0.985 |
| 3 | 0.020 | 0.095 | 0.075 | 2.57 | 0.971 |
| 6 | 0.021 | 0.025 | 0.005 | 0.75 | 1.004 |
| 12 | 0.001 | 0.001 | 0.000 | 0.03 | 1.006 |

Rolling 5-year correlation ranges -0.641 to 0.514 (latest -0.072) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.28 (lags by 12 periods); no Granger causality (best p=0.0581); beats the AR benchmark out-of-sample at h=[1, 3, 6]; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at quarterly frequency · 138 overlapping observations (1992-01-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.804 | 0.809 | 0.005 | -3.29 | 0.991 |
| 3 | 0.554 | 0.571 | 0.016 | -3.30 | 0.986 |
| 6 | 0.256 | 0.290 | 0.033 | -2.42 | 0.979 |
| 12 | 0.122 | 0.123 | 0.001 | -0.44 | 1.006 |

Rolling 5-year correlation ranges -0.578 to 0.679 (latest 0.195) — unstable.


### Target for the overnight rate

peak |ρ| = 0.27 (lags by 9 periods); no Granger causality (best p=0.0613); beats the AR benchmark out-of-sample at h=[6]; relationship unstable over time

Source: Valet V39079 · aligned at quarterly frequency · 69 overlapping observations (2009-04-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.935 | 0.936 | 0.000 | -0.60 | 1.006 |
| 3 | 0.616 | 0.616 | 0.000 | 0.44 | 1.005 |
| 6 | 0.158 | 0.180 | 0.022 | 1.93 | 0.993 |
| 12 | 0.000 | 0.024 | 0.024 | 1.15 | — |

Rolling 5-year correlation ranges -0.522 to 0.317 (latest -0.091) — unstable.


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
