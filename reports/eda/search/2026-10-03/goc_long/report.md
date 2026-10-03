# EDA — GOC_LONG

*Generated 2026-10-03T10:18:44 · Bank of Canada Valet · BD.CDN.LONG.DQ.YLD*

> The yield on the Government of Canada long-term benchmark bond. This series represents the prevailing interest rate for the designated long-term benchmark bond and is used in the Bank of Canada’s reporting of financial market conditions.

## Verdict

**KEEP — informative for: Monthly real GDP by industry, y/y %, Total CPI inflation, y/y %, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 3 marginal passes (Total CPI inflation, y/y %; Monthly real GDP by industry, y/y %; Unemployment rate (SA)), 2 fails (CPI-trim, y/y %; Target for the overnight rate). Every pass is marginal, so this is the weakest kind of KEEP.

*Why:* Passes for 3 of 5 target(s). Marginal for Total CPI inflation, y/y %: the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate. Marginal for Monthly real GDP by industry, y/y %: the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate. Marginal for Unemployment rate (SA): the pass rests only on Granger, so it would not survive a stricter gate. Fails all three tests for CPI-trim, y/y %; Target for the overnight rate. Every pass is marginal, so treat this KEEP as provisional.

|  |  |
|---|---|
| Enter the model as | `diff2` — second difference |
| Why | level and first difference both look non-stationary |
| Series read as | percent (forced by --units percent) |
| Order of integration | I(2) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | monthly |
| History | 25.7 years (2001-01-01 → 2026-10-01, n=310) |

**Strengths**

- beats the AR benchmark for Total CPI inflation, y/y % at h=[1]
- beats the AR benchmark for Monthly real GDP by industry, y/y % at h=[3]

### How this verdict was reached

A variable passes for a target when ANY of the three tests below holds. Passing at least one target gives KEEP, passing none gives WEAK, and a correlation above 0.9 with something already on the shortlist downgrades KEEP to KEEP ONE.

| Test | Passes when | Threshold set in |
|---|---|---|
| Leads the target | peak \|correlation\| >= 0.3 at a positive lead | config.LEAD_CORR |
| Beats the AR benchmark | out-of-sample RMSE ratio < 1.0 at one or more horizons | relationships.oos_gain (fixed at 1.0) |
| Granger causality | lowest p-value across the tested lags < 0.05 | relationships.granger (fixed at 0.05) |

| Target | Leads | Beats AR benchmark | Granger | Result |
|---|---|---|---|---|
| Total CPI inflation, y/y % | no — ρ=-0.05 at lead 0 | yes — best ratio 0.999 (h=[1]) | yes — p=0.0023 at lag 1 | PASS (marginal) |
| CPI-trim, y/y % | no — ρ=-0.01 at lead 0 | no — best ratio 1.003 | no — p=0.3301 at lag 6 | fail |
| Monthly real GDP by industry, y/y % | no — ρ=-0.06 at lead 0 | yes — best ratio 0.999 (h=[3]) | yes — p=0.0454 at lag 12 | PASS (marginal) |
| Unemployment rate (SA) | no — ρ=0.03 at lead 7 | no — best ratio 1.000 | yes — p=0.0210 at lag 9 | PASS (marginal) |
| Target for the overnight rate | no — ρ=-0.02 at lead 0 | no — best ratio 1.006 | no — p=0.3127 at lag 4 | fail |

Passed 3 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** Yield on the Government of Canada long-term (about 30-year) benchmark bond. Daily from 2001.

**Channel.** The far end of the curve: long-run inflation expectations, the neutral rate and term premium, with little policy signal. Mostly pension and insurance demand; moves with global long rates.

**Typical lead.** Weak and slow link to any target; useful mainly as the long-run expectations anchor.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected ?, observed +: ambiguous)

- A rise in the variable is followed by a higher target 1 month later (HAC t = 3.43, p = 0.001). Theory is ambiguous here: long-run inflation expectations lift the yield (positive); tighter credit works the other way (negative), but the far end of the curve moves little with either. The data side with the positive channel over this sample.
- The correlation peaks in the same period (ρ = -0.05): the variable moves with the target, which helps nowcast it more than forecast it.
- The 5-year rolling correlation swings between -0.234 and 0.013 (latest -0.041) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected ?, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.397 at h=1), so the data say nothing reliable about direction.
- The correlation peaks in the same period (ρ = -0.01): the variable moves with the target, which helps nowcast it more than forecast it.
- The 5-year rolling correlation swings between -0.114 and 0.127 (latest -0.032) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected -, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.112 at h=3), so the data say nothing reliable about direction. Theory expects a negative sign: higher long-term borrowing costs slow investment.
- The correlation peaks in the same period (ρ = -0.06): the variable moves with the target, which helps nowcast it more than forecast it.
- The 5-year rolling correlation swings between -0.189 and 0.196 (latest 0.019) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected +, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.202 at h=3), so the data say nothing reliable about direction. Theory expects a positive sign: tighter long-term credit slows investment and hiring.
- The correlation peaks with the variable 7 months ahead (ρ = 0.03), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.13 and 0.142 (latest 0.054) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.491 at h=3), so the data say nothing reliable about direction. Theory expects a positive sign: a higher neutral rate lifts both the long bond and the policy rate over time.
- The correlation peaks in the same period (ρ = -0.02): the variable moves with the target, which helps nowcast it more than forecast it.
- The 5-year rolling correlation swings between -0.211 and 0.098 (latest 0.003) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (second difference), a shock fades by half in 0.6 months. That is fast: period-to-period moves are mostly noise, and the information is in the cumulated change, not the latest print.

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

Analysis below uses **`diff2`** (second difference).

## 3. Stationarity and order of integration

**I(2)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.2848 | no | 0.0100 | non-stationary (both tests agree) |
| `diff` | 0.0000 | yes | 0.0394 | conflicting (ADF says stationary, KPSS disagrees) — likely trend-stationary or near-unit-root |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.115 |
| Trend strength | 0.983 |
| Seasonal dummy F-test p | 0.0079 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | -0.339 |
| Shock half-life | 0.6 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0000 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 310 | 3.401 | 1.249 | 1.002 | 3.380 | 6.019 | 0.26 |
| pre-2020 | 228 | 3.606 | 1.283 | 1.441 | 3.692 | 6.019 | 0.21 |
| 2020-2021 | 24 | 1.531 | 0.369 | 1.002 | 1.520 | 2.112 | 0.06 |
| post-2022 | 58 | 3.369 | 0.455 | 1.995 | 3.362 | 4.280 | -0.66 |

### `diff2`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 308 | 0.000 | 0.175 | -0.557 | 0.001 | 0.662 | 0.23 |
| pre-2020 | 226 | 0.000 | 0.163 | -0.453 | 0.000 | 0.619 | 0.43 |
| 2020-2021 | 24 | -0.014 | 0.144 | -0.311 | 0.014 | 0.209 | -0.54 |
| post-2022 | 58 | 0.006 | 0.230 | -0.557 | -0.001 | 0.662 | -0.03 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

1 observations (0.32%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 2024-01-01 | 0.662 | 4.00 |

CUSUM test on recursive residuals: p = 1.0000 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 0.40 | 0.6733 | no |
| COVID-19 shock | 0.20 | 0.8160 | no |
| 2022 tightening cycle | 0.27 | 0.7667 | no |

**no break detected at the tested dates**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | 0 | -0.051 | -0.051 | 0.0023 | 0.9992 @ h=1 |
| CPI-trim, y/y % | 0 | -0.013 | -0.013 | 0.3301 | 1.0026 @ h=1 |
| Monthly real GDP by industry, y/y % | 0 | -0.058 | -0.058 | 0.0454 | 0.9988 @ h=3 |
| Unemployment rate (SA) | 7 | 0.034 | 0.032 | 0.0210 | 1.0005 @ h=3 |
| Target for the overnight rate | 0 | -0.015 | -0.015 | 0.3127 | 1.0061 @ h=1 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.05 (moves contemporaneously with periods); Granger-causes at lag 1 (p=0.0023); beats the AR benchmark out-of-sample at h=[1]; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at monthly frequency · 306 overlapping observations (2001-03-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.890 | 0.893 | 0.003 | 3.43 | 0.999 |
| 3 | 0.656 | 0.657 | 0.001 | 1.38 | 1.002 |
| 6 | 0.372 | 0.373 | 0.001 | 1.08 | 1.004 |
| 12 | 0.046 | 0.047 | 0.001 | 1.40 | 1.002 |

Rolling 5-year correlation ranges -0.234 to 0.013 (latest -0.041) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.01 (moves contemporaneously with periods); no Granger causality (best p=0.3301); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet CPI_TRIM · aligned at monthly frequency · 306 overlapping observations (2001-03-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.970 | 0.970 | 0.000 | 0.85 | 1.003 |
| 3 | 0.893 | 0.893 | 0.000 | 0.04 | 1.004 |
| 6 | 0.706 | 0.706 | 0.000 | 0.80 | 1.004 |
| 12 | 0.346 | 0.346 | 0.000 | 0.63 | 1.003 |

Rolling 5-year correlation ranges -0.114 to 0.127 (latest -0.032) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.06 (moves contemporaneously with periods); Granger-causes at lag 12 (p=0.0454); beats the AR benchmark out-of-sample at h=[3]; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at monthly frequency · 305 overlapping observations (2001-03-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.751 | 0.751 | 0.000 | 0.41 | 1.002 |
| 3 | 0.270 | 0.274 | 0.004 | 1.59 | 0.999 |
| 6 | 0.086 | 0.086 | 0.000 | 0.14 | 1.002 |
| 12 | 0.063 | 0.063 | 0.000 | 0.36 | 1.003 |

Rolling 5-year correlation ranges -0.189 to 0.196 (latest 0.019) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.03 (leads by 7 periods); Granger-causes at lag 9 (p=0.021); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at monthly frequency · 306 overlapping observations (2001-03-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.872 | 0.872 | 0.000 | -0.98 | 1.001 |
| 3 | 0.490 | 0.492 | 0.002 | -1.28 | 1.000 |
| 6 | 0.251 | 0.251 | 0.001 | -0.95 | 1.002 |
| 12 | 0.042 | 0.042 | 0.000 | -0.43 | 1.003 |

Rolling 5-year correlation ranges -0.13 to 0.142 (latest 0.054) — unstable.


### Target for the overnight rate

peak |ρ| = 0.02 (moves contemporaneously with periods); no Granger causality (best p=0.3127); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet V39079 · aligned at monthly frequency · 211 overlapping observations (2009-04-01 → 2026-10-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.990 | 0.990 | 0.000 | 0.14 | 1.006 |
| 3 | 0.931 | 0.931 | 0.000 | 0.69 | 1.006 |
| 6 | 0.785 | 0.785 | 0.000 | 0.03 | 1.008 |
| 12 | 0.433 | 0.433 | 0.000 | 0.09 | 1.010 |

Rolling 5-year correlation ranges -0.211 to 0.098 (latest 0.003) — unstable.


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
