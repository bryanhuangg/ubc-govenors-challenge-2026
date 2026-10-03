# EDA — BOS_LABOUR_SHORTAGE

*Generated 2026-10-03T10:26:35 · Bank of Canada Valet · INDINF_SLSALLSEC_Q*

> Labour shortage (% firms, Business Outlook Survey)

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Target for the overnight rate, Total CPI inflation, y/y %, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 4 marginal passes (Total CPI inflation, y/y %; CPI-trim, y/y %; Unemployment rate (SA); Target for the overnight rate), 1 fail (Monthly real GDP by industry, y/y %). Every pass is marginal, so this is the weakest kind of KEEP.

*Why:* Passes for 4 of 5 target(s). Marginal for Total CPI inflation, y/y %: the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate. Marginal for CPI-trim, y/y %: the pass rests only on an RMSE gain under 2%, so it would not survive a stricter gate. Marginal for Unemployment rate (SA): the pass rests only on an RMSE gain under 2%, so it would not survive a stricter gate. Marginal for Target for the overnight rate: the pass rests only on Granger, so it would not survive a stricter gate. Fails all three tests for Monthly real GDP by industry, y/y %. Every pass is marginal, so treat this KEEP as provisional.

|  |  |
|---|---|
| Enter the model as | `diff` — first difference |
| Why | already expressed as a rate and I(1) in levels; the first difference is the change in percentage points, which is how the Bank discusses it |
| Series read as | percent (forced by --units percent) |
| Order of integration | I(1) |
| Seasonality | moderate seasonality — check whether the source is already SA |
| Frequency | quarterly |
| History | 28.8 years (1997-07-01 → 2026-04-01, n=116) |

**Strengths**

- beats the AR benchmark for Total CPI inflation, y/y % at h=[1, 3]
- beats the AR benchmark for CPI-trim, y/y % at h=[1, 3]
- beats the AR benchmark for Unemployment rate (SA) at h=[6]

**Red flags**

- 3.5% of observations are outliers
- structural break at 2008-09 financial crisis — expect a Q&A question on this

### How this verdict was reached

A variable passes for a target when ANY of the three tests below holds. Passing at least one target gives KEEP, passing none gives WEAK, and a correlation above 0.9 with something already on the shortlist downgrades KEEP to KEEP ONE.

| Test | Passes when | Threshold set in |
|---|---|---|
| Leads the target | peak \|correlation\| >= 0.3 at a positive lead | config.LEAD_CORR |
| Beats the AR benchmark | out-of-sample RMSE ratio < 1.0 at one or more horizons | relationships.oos_gain (fixed at 1.0) |
| Granger causality | lowest p-value across the tested lags < 0.05 | relationships.granger (fixed at 0.05) |

| Target | Leads | Beats AR benchmark | Granger | Result |
|---|---|---|---|---|
| Total CPI inflation, y/y % | no — ρ=0.18 at lead 3 | yes — best ratio 0.984 (h=[1, 3]) | yes — p=0.0443 at lag 3 | PASS (marginal) |
| CPI-trim, y/y % | no — ρ=-0.14 at lead -4 | yes — best ratio 0.993 (h=[1, 3]) | no — p=0.0756 at lag 12 | PASS (marginal) |
| Monthly real GDP by industry, y/y % | no — ρ=-0.21 at lead -6 | no — best ratio 1.003 | no — p=0.1888 at lag 2 | fail |
| Unemployment rate (SA) | no — ρ=0.21 at lead -5 | yes — best ratio 0.997 (h=[6]) | no — p=0.1602 at lag 5 | PASS (marginal) |
| Target for the overnight rate | no — ρ=-0.21 at lead -1 | no — best ratio 1.004 | yes — p=0.0253 at lag 11 | PASS (marginal) |

Passed 4 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** Share of firms in the Business Outlook Survey reporting labour shortages that restrict their ability to meet demand, all sectors, quarterly from 1997Q3.

**Channel.** Firms report shortages before wages move, so this is an early read on labour-market tightness and the wage pressure to come. It is the Bank's own survey, so it also shapes the Bank's view directly.

**Typical lead.** Leads wage growth by 1 to 3 quarters and core inflation by 2 to 4.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 3 quarters later (HAC t = 2.06, p = 0.039), which is the sign theory expects: shortages mean wage pressure and firms at capacity.
- The correlation peaks with the variable 3 quarters ahead (ρ = 0.18), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.355 and 0.437 (latest 0.036) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected +, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.113 at h=1), so the data say nothing reliable about direction. Theory expects a positive sign: shortages feed wages and core inflation with a lag.
- The correlation peaks with the target 4 quarters ahead (ρ = -0.14): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.537 and 0.295 (latest -0.046) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected ?, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.416 at h=3), so the data say nothing reliable about direction.
- The correlation peaks with the target 6 quarters ahead (ρ = -0.21): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.111 and 0.515 (latest 0.424) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected -, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.125 at h=6), so the data say nothing reliable about direction. Theory expects a negative sign: firms short of labour keep hiring.
- The correlation peaks with the target 5 quarters ahead (ρ = 0.21): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.458 and 0.39 (latest 0.302) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.165 at h=6), so the data say nothing reliable about direction. Theory expects a positive sign: the Bank reads reported shortages as capacity pressure and tightens.
- The correlation peaks with the target 1 quarter ahead (ρ = -0.21): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.565 and 0.133 (latest -0.551) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (first difference), a shock fades by half in 0.8 quarters. That is fast: period-to-period moves are mostly noise, and the information is in the cumulated change, not the latest print.
- Its dynamics shift at 2008-09 financial crisis (Chow test, 5%). Evidence from before the break may not describe today's economy, so lean on the post-break sample when defending the relationship.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 116 |
| Span | 1997-07-01 → 2026-04-01 |
| Frequency | quarterly (median gap 92.0 days) |
| Missing periods | 0 |
| Gaps | 0 |
| Duplicate dates | 0 |
| Longest flat run | 1 |
| Last observation | 2026-04-01 (2.0 periods ago) |
| Publication lag | — |

## 2. Transform choice

Transforms defined for this series: `level`, `log`, `diff`, `log_diff`, `pct`, `saar`, `yoy`, `diff2`.

Analysis below uses **`diff`** (first difference).

## 3. Stationarity and order of integration

**I(1)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.2682 | no | 0.0100 | non-stationary (both tests agree) |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.575 |
| Trend strength | 0.903 |
| Seasonal dummy F-test p | 0.0674 |
| Verdict | moderate seasonality — check whether the source is already SA |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | -0.431 |
| Shock half-life | 0.8 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0000 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 116 | 30.793 | 12.021 | 7.000 | 30.500 | 68.000 | 0.62 |
| pre-2020 | 90 | 32.056 | 12.365 | 7.000 | 31.000 | 68.000 | 0.58 |
| 2020-2021 | 8 | 27.625 | 8.879 | 13.000 | 26.500 | 41.000 | -0.06 |
| post-2022 | 18 | 25.889 | 10.295 | 13.000 | 22.000 | 46.000 | 0.57 |

### `diff`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 115 | -0.304 | 8.891 | -35.000 | -1.000 | 37.000 | -0.09 |
| pre-2020 | 89 | -0.225 | 9.458 | -35.000 | -1.000 | 37.000 | -0.13 |
| 2020-2021 | 8 | 1.250 | 10.320 | -15.000 | 3.000 | 13.000 | -0.41 |
| post-2022 | 18 | -1.389 | 4.565 | -8.000 | -1.000 | 9.000 | 0.46 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

4 observations (3.48%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 1999-04-01 | 37.000 | 6.41 |
| 1998-07-01 | -35.000 | -5.73 |
| 1999-07-01 | -32.000 | -5.23 |
| 2000-04-01 | 23.000 | 4.05 |

CUSUM test on recursive residuals: p = 0.9925 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 3.87 | 0.0237 | yes |
| COVID-19 shock | 1.54 | 0.2182 | no |
| 2022 tightening cycle | 0.86 | 0.4273 | no |

**structural break indicated at: 2008-09 financial crisis**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | 3 | 0.182 | 0.011 | 0.0443 | 0.9836 @ h=3 |
| CPI-trim, y/y % | -4 | -0.144 | -0.041 | 0.0756 | 0.9932 @ h=3 |
| Monthly real GDP by industry, y/y % | -6 | -0.212 | 0.156 | 0.1888 | 1.0026 @ h=12 |
| Unemployment rate (SA) | -5 | 0.214 | -0.040 | 0.1602 | 0.9965 @ h=6 |
| Target for the overnight rate | -1 | -0.213 | -0.200 | 0.0253 | 1.0038 @ h=1 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.18 (leads by 3 periods); Granger-causes at lag 3 (p=0.0443); beats the AR benchmark out-of-sample at h=[1, 3]; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at quarterly frequency · 115 overlapping observations (1997-10-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.737 | 0.741 | 0.005 | 1.65 | 0.996 |
| 3 | 0.207 | 0.240 | 0.033 | 2.06 | 0.984 |
| 6 | 0.002 | 0.002 | 0.000 | 0.16 | 1.006 |
| 12 | 0.003 | 0.003 | 0.000 | 0.01 | 1.005 |

Rolling 5-year correlation ranges -0.355 to 0.437 (latest 0.036) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.14 (lags by 4 periods); no Granger causality (best p=0.0756); beats the AR benchmark out-of-sample at h=[1, 3]; relationship unstable over time

Source: Valet CPI_TRIM · aligned at quarterly frequency · 115 overlapping observations (1997-10-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.915 | 0.916 | 0.001 | 1.58 | 0.993 |
| 3 | 0.547 | 0.556 | 0.009 | 1.51 | 0.993 |
| 6 | 0.190 | 0.195 | 0.005 | 1.14 | 1.002 |
| 12 | 0.037 | 0.037 | 0.000 | 0.54 | 1.005 |

Rolling 5-year correlation ranges -0.537 to 0.295 (latest -0.046) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.21 (lags by 6 periods); no Granger causality (best p=0.1888); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at quarterly frequency · 114 overlapping observations (1998-01-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.429 | 0.429 | 0.000 | 0.02 | 1.003 |
| 3 | 0.020 | 0.028 | 0.008 | 0.81 | 1.003 |
| 6 | 0.021 | 0.021 | 0.000 | -0.09 | 1.006 |
| 12 | 0.001 | 0.002 | 0.001 | 0.57 | 1.003 |

Rolling 5-year correlation ranges -0.111 to 0.515 (latest 0.424) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.21 (lags by 5 periods); no Granger causality (best p=0.1602); beats the AR benchmark out-of-sample at h=[6]; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at quarterly frequency · 115 overlapping observations (1997-10-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.554 | 0.555 | 0.001 | -1.02 | 1.002 |
| 3 | 0.155 | 0.156 | 0.000 | -0.21 | 1.004 |
| 6 | 0.006 | 0.019 | 0.013 | -1.53 | 0.997 |
| 12 | 0.026 | 0.027 | 0.001 | 0.45 | 1.002 |

Rolling 5-year correlation ranges -0.458 to 0.39 (latest 0.302) — unstable.


### Target for the overnight rate

peak |ρ| = 0.21 (lags by 1 periods); Granger-causes at lag 11 (p=0.0253); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet V39079 · aligned at quarterly frequency · 69 overlapping observations (2009-04-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.935 | 0.936 | 0.000 | 0.94 | 1.004 |
| 3 | 0.616 | 0.616 | 0.001 | 0.68 | 1.004 |
| 6 | 0.158 | 0.169 | 0.011 | 1.39 | 1.007 |
| 12 | 0.000 | 0.001 | 0.001 | 0.49 | — |

Rolling 5-year correlation ranges -0.565 to 0.133 (latest -0.551) — unstable.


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
