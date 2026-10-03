# EDA — WAGE_SEPH

*Generated 2026-10-03T10:23:30 · Bank of Canada Valet · INDINF_SEPHWC_M*

> Year-over-year percentage change

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Total CPI inflation, y/y %, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 4 marginal passes (Total CPI inflation, y/y %; CPI-trim, y/y %; Monthly real GDP by industry, y/y %; Unemployment rate (SA)), 1 fail (Target for the overnight rate). Every pass is marginal, so this is the weakest kind of KEEP.

*Why:* Passes for 4 of 5 target(s). Marginal for Total CPI inflation, y/y %: the pass rests only on Granger, so it would not survive a stricter gate. Marginal for CPI-trim, y/y %: the pass rests only on Granger, so it would not survive a stricter gate. Marginal for Monthly real GDP by industry, y/y %: the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate. Marginal for Unemployment rate (SA): the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate. Fails all three tests for Target for the overnight rate. Every pass is marginal, so treat this KEEP as provisional.

|  |  |
|---|---|
| Enter the model as | `diff` — first difference |
| Why | already expressed as a rate and I(1) in levels; the first difference is the change in percentage points, which is how the Bank discusses it |
| Series read as | percent (forced by --units percent) |
| Order of integration | I(1) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | monthly |
| History | 28.4 years (1998-01-01 → 2026-06-01, n=342) |

**Strengths**

- beats the AR benchmark for Monthly real GDP by industry, y/y % at h=[1]
- beats the AR benchmark for Unemployment rate (SA) at h=[1]

**Red flags**

- last observation is 4.0 periods old — check if discontinued
- structural break at COVID-19 shock — expect a Q&A question on this

### How this verdict was reached

A variable passes for a target when ANY of the three tests below holds. Passing at least one target gives KEEP, passing none gives WEAK, and a correlation above 0.9 with something already on the shortlist downgrades KEEP to KEEP ONE.

| Test | Passes when | Threshold set in |
|---|---|---|
| Leads the target | peak \|correlation\| >= 0.3 at a positive lead | config.LEAD_CORR |
| Beats the AR benchmark | out-of-sample RMSE ratio < 1.0 at one or more horizons | relationships.oos_gain (fixed at 1.0) |
| Granger causality | lowest p-value across the tested lags < 0.05 | relationships.granger (fixed at 0.05) |

| Target | Leads | Beats AR benchmark | Granger | Result |
|---|---|---|---|---|
| Total CPI inflation, y/y % | no — ρ=0.07 at lead -7 | no — best ratio 1.000 | yes — p=0.0057 at lag 5 | PASS (marginal) |
| CPI-trim, y/y % | no — ρ=0.04 at lead -3 | no — best ratio 1.002 | yes — p=0.0202 at lag 9 | PASS (marginal) |
| Monthly real GDP by industry, y/y % | no — ρ=-0.16 at lead 1 | yes — best ratio 0.997 (h=[1]) | yes — p=0.0066 at lag 1 | PASS (marginal) |
| Unemployment rate (SA) | no — ρ=-0.11 at lead -11 | yes — best ratio 0.997 (h=[1]) | yes — p=0.0351 at lag 1 | PASS (marginal) |
| Target for the overnight rate | no — ρ=0.03 at lead 10 | no — best ratio 1.004 | no — p=0.2799 at lag 3 | fail |

Passed 4 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** Year-over-year growth of average weekly earnings from the Survey of Employment, Payrolls and Hours, as published in the Bank's wage-common inputs. Monthly from 1998.

**Channel.** Payroll-based wage growth, less affected by survey noise than the LFS but moved by hours worked. Same unit-cost channel to core inflation.

**Typical lead.** Unit costs pass into core prices over 2 to 4 quarters.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected +, observed -: contradicts)

- A rise in the variable is followed by a lower target 1 month later (HAC t = -2.39, p = 0.017). **Counter-intuitive:** theory expects a positive sign (wage growth raises service prices and signals a tight labour market). The usual explanation: wages follow past inflation as much as they lead it. Expect a Q&A question on this.
- The correlation peaks with the target 7 months ahead (ρ = 0.07): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.121 and 0.142 (latest 0.029) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected +, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.140 at h=6), so the data say nothing reliable about direction. Theory expects a positive sign: wage growth above productivity raises unit costs and core prices.
- The correlation peaks with the target 3 months ahead (ρ = 0.04): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.088 and 0.174 (latest 0.008) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected ?, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.111 at h=1), so the data say nothing reliable about direction.
- The correlation peaks with the variable 1 month ahead (ρ = -0.16), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.332 and 0.16 (latest 0.096) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected -, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.167 at h=1), so the data say nothing reliable about direction. Theory expects a negative sign: earnings rise when the labour market is tight.
- The correlation peaks with the target 11 months ahead (ρ = -0.11): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.196 and 0.255 (latest 0.002) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.666 at h=12), so the data say nothing reliable about direction. Theory expects a positive sign: the Bank tightens against wage growth above productivity.
- The correlation peaks with the variable 10 months ahead (ρ = 0.03), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.106 and 0.106 (latest -0.08) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (first difference), a shock fades by half in 0.6 months. That is fast: period-to-period moves are mostly noise, and the information is in the cumulated change, not the latest print.
- Its dynamics shift at COVID-19 shock (Chow test, 5%). Evidence from before the break may not describe today's economy, so lean on the post-break sample when defending the relationship.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 342 |
| Span | 1998-01-01 → 2026-06-01 |
| Frequency | monthly (median gap 31.0 days) |
| Missing periods | 0 |
| Gaps | 0 |
| Duplicate dates | 0 |
| Longest flat run | 1 |
| Last observation | 2026-06-01 (4.0 periods ago) |
| Publication lag | — |

## 2. Transform choice

Transforms defined for this series: `level`, `diff`, `pct`, `yoy`, `diff2`.

Analysis below uses **`diff`** (first difference).

## 3. Stationarity and order of integration

**I(1)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.1145 | no | 0.0274 | non-stationary (both tests agree) |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.000 |
| Trend strength | 0.584 |
| Seasonal dummy F-test p | 1.0000 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | -0.320 |
| Shock half-life | 0.6 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0000 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 342 | 2.744 | 1.278 | -0.800 | 2.600 | 6.300 | 0.41 |
| pre-2020 | 264 | 2.468 | 1.156 | -0.800 | 2.350 | 6.300 | 0.53 |
| 2020-2021 | 24 | 3.488 | 1.776 | 0.400 | 3.500 | 6.300 | -0.12 |
| post-2022 | 54 | 3.761 | 0.912 | 1.900 | 3.700 | 6.100 | 0.66 |

### `diff`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 341 | 0.007 | 0.808 | -2.600 | 0.000 | 3.000 | 0.06 |
| pre-2020 | 263 | 0.007 | 0.797 | -2.000 | 0.000 | 2.100 | 0.04 |
| 2020-2021 | 24 | -0.037 | 1.073 | -2.600 | 0.000 | 2.100 | -0.57 |
| post-2022 | 54 | 0.024 | 0.744 | -1.100 | -0.050 | 3.000 | 1.07 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

0 observations (0.00%) exceed a robust z-score of 4.0 using median/MAD.

CUSUM test on recursive residuals: p = 0.9989 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 0.08 | 0.9191 | no |
| COVID-19 shock | 6.43 | 0.0018 | yes |
| 2022 tightening cycle | 0.25 | 0.7822 | no |

**structural break indicated at: COVID-19 shock**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | -7 | 0.070 | 0.004 | 0.0057 | 1.0003 @ h=1 |
| CPI-trim, y/y % | -3 | 0.036 | 0.026 | 0.0202 | 1.0017 @ h=6 |
| Monthly real GDP by industry, y/y % | 1 | -0.155 | -0.098 | 0.0066 | 0.9968 @ h=1 |
| Unemployment rate (SA) | -11 | -0.112 | 0.005 | 0.0351 | 0.9967 @ h=1 |
| Target for the overnight rate | 10 | 0.032 | 0.008 | 0.2799 | 1.0035 @ h=3 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.07 (lags by 7 periods); Granger-causes at lag 5 (p=0.0057); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at monthly frequency · 341 overlapping observations (1998-02-01 → 2026-06-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.890 | 0.892 | 0.002 | -2.39 | 1.000 |
| 3 | 0.661 | 0.661 | 0.000 | -0.27 | 1.005 |
| 6 | 0.382 | 0.384 | 0.003 | -1.71 | 1.003 |
| 12 | 0.043 | 0.043 | 0.000 | -0.31 | 1.003 |

Rolling 5-year correlation ranges -0.121 to 0.142 (latest 0.029) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.04 (lags by 3 periods); Granger-causes at lag 9 (p=0.0202); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet CPI_TRIM · aligned at monthly frequency · 341 overlapping observations (1998-02-01 → 2026-06-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.971 | 0.971 | 0.000 | -0.65 | 1.005 |
| 3 | 0.897 | 0.897 | 0.000 | -0.78 | 1.004 |
| 6 | 0.718 | 0.719 | 0.001 | -1.48 | 1.002 |
| 12 | 0.361 | 0.363 | 0.002 | -0.93 | 1.002 |

Rolling 5-year correlation ranges -0.088 to 0.174 (latest 0.008) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.16 (leads by 1 periods); Granger-causes at lag 1 (p=0.0066); beats the AR benchmark out-of-sample at h=[1]; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at monthly frequency · 341 overlapping observations (1998-02-01 → 2026-06-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.774 | 0.779 | 0.005 | -1.59 | 0.997 |
| 3 | 0.320 | 0.323 | 0.002 | 1.35 | 1.002 |
| 6 | 0.126 | 0.126 | 0.000 | 0.24 | 1.002 |
| 12 | 0.028 | 0.028 | 0.000 | -0.05 | 1.004 |

Rolling 5-year correlation ranges -0.332 to 0.16 (latest 0.096) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.11 (lags by 11 periods); Granger-causes at lag 1 (p=0.0351); beats the AR benchmark out-of-sample at h=[1]; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at monthly frequency · 341 overlapping observations (1998-02-01 → 2026-06-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.877 | 0.878 | 0.002 | 1.38 | 0.997 |
| 3 | 0.507 | 0.508 | 0.001 | 0.76 | 1.002 |
| 6 | 0.266 | 0.266 | 0.000 | 0.46 | 1.002 |
| 12 | 0.045 | 0.046 | 0.001 | 0.67 | 1.004 |

Rolling 5-year correlation ranges -0.196 to 0.255 (latest 0.002) — unstable.


### Target for the overnight rate

peak |ρ| = 0.03 (leads by 10 periods); no Granger causality (best p=0.2799); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet V39079 · aligned at monthly frequency · 207 overlapping observations (2009-04-01 → 2026-06-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.990 | 0.990 | 0.000 | -0.33 | 1.004 |
| 3 | 0.931 | 0.931 | 0.000 | 0.16 | 1.004 |
| 6 | 0.785 | 0.785 | 0.000 | 0.06 | 1.005 |
| 12 | 0.433 | 0.433 | 0.000 | 0.43 | 1.004 |

Rolling 5-year correlation ranges -0.106 to 0.106 (latest -0.08) — unstable.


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
