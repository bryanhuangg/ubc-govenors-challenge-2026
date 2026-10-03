# EDA — WAGE_LFS_MICRO

*Generated 2026-10-03T10:23:45 · Bank of Canada Valet · INDINF_LFSMICRO_M*

> Year-over-year percentage change

## Verdict

**KEEP — informative for: Target for the overnight rate, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 2 marginal passes (Unemployment rate (SA); Target for the overnight rate), 3 fails (Total CPI inflation, y/y %; CPI-trim, y/y %; Monthly real GDP by industry, y/y %). Every pass is marginal, so this is the weakest kind of KEEP.

*Why:* Passes for 2 of 5 target(s). Marginal for Unemployment rate (SA): the pass rests only on an RMSE gain under 2%, so it would not survive a stricter gate. Marginal for Target for the overnight rate: the pass rests only on an RMSE gain under 2%, so it would not survive a stricter gate. Fails all three tests for Total CPI inflation, y/y %; CPI-trim, y/y %; Monthly real GDP by industry, y/y %. Every pass is marginal, so treat this KEEP as provisional.

|  |  |
|---|---|
| Enter the model as | `diff` — first difference |
| Why | already expressed as a rate and I(1) in levels; the first difference is the change in percentage points, which is how the Bank discusses it |
| Series read as | percent (forced by --units percent) |
| Order of integration | I(1) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | monthly |
| History | 28.5 years (1998-01-01 → 2026-07-01, n=343) |

**Strengths**

- beats the AR benchmark for Unemployment rate (SA) at h=[12]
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
| Total CPI inflation, y/y % | no — ρ=0.12 at lead -2 | no — best ratio 1.002 | no — p=0.1798 at lag 8 | fail |
| CPI-trim, y/y % | no — ρ=-0.07 at lead -12 | no — best ratio 1.002 | no — p=0.1548 at lag 8 | fail |
| Monthly real GDP by industry, y/y % | no — ρ=0.15 at lead -4 | no — best ratio 1.000 | no — p=0.3596 at lag 2 | fail |
| Unemployment rate (SA) | no — ρ=-0.08 at lead 12 | yes — best ratio 0.999 (h=[12]) | no — p=0.3981 at lag 1 | PASS (marginal) |
| Target for the overnight rate | no — ρ=-0.11 at lead -11 | yes — best ratio 0.993 (h=[1, 3, 6, 12]) | no — p=0.2120 at lag 3 | PASS (marginal) |

Passed 2 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** The Bank's composition-adjusted wage measure built from LFS microdata, year-over-year growth, monthly from 1998.

**Channel.** Wage growth with the job-mix effects stripped out, so it tracks the price of labour rather than who is employed. The cleanest of the wage measures for the unit-cost channel.

**Typical lead.** Unit costs pass into core prices over 2 to 4 quarters.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected +, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.168 at h=6), so the data say nothing reliable about direction. Theory expects a positive sign: wage growth raises service prices and signals a tight labour market.
- The correlation peaks with the target 2 months ahead (ρ = 0.12): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.258 and 0.31 (latest 0.283) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected +, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.295 at h=6), so the data say nothing reliable about direction. Theory expects a positive sign: wage growth above productivity raises unit costs and core prices.
- The correlation peaks with the target 12 months ahead (ρ = -0.07): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.291 and 0.289 (latest 0.254) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected ?, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.151 at h=3), so the data say nothing reliable about direction.
- The correlation peaks with the target 4 months ahead (ρ = 0.15): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.226 and 0.331 (latest 0.324) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected -, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.093 at h=12), so the data say nothing reliable about direction. Theory expects a negative sign: wages rise when the labour market is tight.
- The correlation peaks with the variable 12 months ahead (ρ = -0.08), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.317 and 0.161 (latest -0.133) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.103 at h=6), so the data say nothing reliable about direction. Theory expects a positive sign: the Bank tightens against wage growth above productivity.
- The correlation peaks with the target 11 months ahead (ρ = -0.11): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.239 and 0.187 (latest -0.196) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (first difference), a shock fades by half in 0.4 months. That is fast: period-to-period moves are mostly noise, and the information is in the cumulated change, not the latest print.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 343 |
| Span | 1998-01-01 → 2026-07-01 |
| Frequency | monthly (median gap 31.0 days) |
| Missing periods | 0 |
| Gaps | 0 |
| Duplicate dates | 0 |
| Longest flat run | 2 |
| Last observation | 2026-07-01 (3.0 periods ago) |
| Publication lag | — |

## 2. Transform choice

Transforms defined for this series: `level`, `log`, `diff`, `log_diff`, `pct`, `saar`, `yoy`, `diff2`.

Analysis below uses **`diff`** (first difference).

## 3. Stationarity and order of integration

**I(1)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.1319 | no | 0.0457 | non-stationary (both tests agree) |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.0417 | conflicting (ADF says stationary, KPSS disagrees) — likely trend-stationary or near-unit-root |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.000 |
| Trend strength | 0.847 |
| Seasonal dummy F-test p | 1.0000 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | -0.194 |
| Shock half-life | 0.4 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0239 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 343 | 2.641 | 0.814 | 0.700 | 2.600 | 4.900 | 0.42 |
| pre-2020 | 264 | 2.427 | 0.700 | 0.700 | 2.300 | 4.500 | 0.42 |
| 2020-2021 | 24 | 2.621 | 0.458 | 1.700 | 2.600 | 3.300 | -0.38 |
| post-2022 | 55 | 3.676 | 0.642 | 2.200 | 3.800 | 4.900 | -0.25 |

### `diff`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 342 | 0.003 | 0.292 | -0.900 | 0.000 | 0.900 | 0.08 |
| pre-2020 | 263 | 0.004 | 0.293 | -0.900 | 0.000 | 0.900 | 0.11 |
| 2020-2021 | 24 | 0.033 | 0.302 | -0.600 | 0.050 | 0.500 | -0.44 |
| post-2022 | 55 | -0.018 | 0.287 | -0.500 | -0.100 | 0.600 | 0.17 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

0 observations (0.00%) exceed a robust z-score of 4.0 using median/MAD.

CUSUM test on recursive residuals: p = 0.8555 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 0.26 | 0.7700 | no |
| COVID-19 shock | 0.14 | 0.8648 | no |
| 2022 tightening cycle | 0.19 | 0.8275 | no |

**no break detected at the tested dates**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | -2 | 0.121 | 0.060 | 0.1798 | 1.0018 @ h=6 |
| CPI-trim, y/y % | -12 | -0.075 | 0.047 | 0.1548 | 1.0019 @ h=6 |
| Monthly real GDP by industry, y/y % | -4 | 0.154 | 0.023 | 0.3596 | 1.0005 @ h=3 |
| Unemployment rate (SA) | 12 | -0.085 | -0.043 | 0.3981 | 0.9994 @ h=12 |
| Target for the overnight rate | -11 | -0.111 | -0.029 | 0.2120 | 0.9927 @ h=12 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.12 (lags by 2 periods); no Granger causality (best p=0.1798); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at monthly frequency · 342 overlapping observations (1998-02-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.890 | 0.890 | 0.000 | 1.08 | 1.004 |
| 3 | 0.661 | 0.661 | 0.000 | 0.68 | 1.008 |
| 6 | 0.382 | 0.385 | 0.003 | 1.38 | 1.002 |
| 12 | 0.043 | 0.043 | 0.001 | 0.56 | 1.002 |

Rolling 5-year correlation ranges -0.258 to 0.31 (latest 0.283) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.07 (lags by 12 periods); no Granger causality (best p=0.1548); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet CPI_TRIM · aligned at monthly frequency · 342 overlapping observations (1998-02-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.971 | 0.971 | 0.000 | -0.04 | 1.005 |
| 3 | 0.897 | 0.897 | 0.000 | 0.07 | 1.004 |
| 6 | 0.718 | 0.719 | 0.001 | 1.05 | 1.002 |
| 12 | 0.361 | 0.362 | 0.000 | 0.58 | 1.002 |

Rolling 5-year correlation ranges -0.291 to 0.289 (latest 0.254) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.15 (lags by 4 periods); no Granger causality (best p=0.3596); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at monthly frequency · 342 overlapping observations (1998-02-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.774 | 0.774 | 0.000 | 0.50 | 1.002 |
| 3 | 0.320 | 0.322 | 0.002 | 1.44 | 1.000 |
| 6 | 0.126 | 0.126 | 0.001 | 0.74 | 1.003 |
| 12 | 0.028 | 0.030 | 0.002 | 0.82 | 1.003 |

Rolling 5-year correlation ranges -0.226 to 0.331 (latest 0.324) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.08 (leads by 12 periods); no Granger causality (best p=0.3981); beats the AR benchmark out-of-sample at h=[12]; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at monthly frequency · 342 overlapping observations (1998-02-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.877 | 0.877 | 0.000 | 1.16 | 1.001 |
| 3 | 0.507 | 0.507 | 0.000 | -0.44 | 1.001 |
| 6 | 0.266 | 0.269 | 0.003 | -1.22 | 1.001 |
| 12 | 0.045 | 0.051 | 0.005 | -1.68 | 0.999 |

Rolling 5-year correlation ranges -0.317 to 0.161 (latest -0.133) — unstable.


### Target for the overnight rate

peak |ρ| = 0.11 (lags by 11 periods); no Granger causality (best p=0.212); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: Valet V39079 · aligned at monthly frequency · 208 overlapping observations (2009-04-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.990 | 0.990 | 0.000 | 1.26 | 0.999 |
| 3 | 0.931 | 0.932 | 0.001 | 1.48 | 0.998 |
| 6 | 0.785 | 0.788 | 0.003 | 1.63 | 0.996 |
| 12 | 0.433 | 0.445 | 0.012 | 1.53 | 0.993 |

Rolling 5-year correlation ranges -0.239 to 0.187 (latest -0.196) — unstable.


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
