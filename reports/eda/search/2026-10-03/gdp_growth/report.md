# EDA — GDP_GROWTH

*Generated 2026-10-03T10:23:06 · Statistics Canada · v62305752 (table 36100104)*

> Canada;Chained (2017) dollars;Seasonally adjusted at annual rates;Gross domestic product at market prices

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Target for the overnight rate, Total CPI inflation, y/y %**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 3 clear passes (Total CPI inflation, y/y %; CPI-trim, y/y %; Target for the overnight rate), 1 marginal pass (Monthly real GDP by industry, y/y %), 1 fail (Unemployment rate (SA)).

*Why:* Passes for 4 of 5 target(s). Strongest evidence is for Target for the overnight rate: it leads it by 6 quarters with |ρ| = 0.46, above the 0.3 floor; it beats the AR benchmark out of sample at h=[3, 6] (best RMSE ratio 0.925, a 7.5% gain); it Granger-causes it (p = 0.0322 at lag 1). Also a clear pass for Total CPI inflation, y/y %; CPI-trim, y/y %. Marginal for Monthly real GDP by industry, y/y %: the pass rests only on an RMSE gain under 2%, so it would not survive a stricter gate. Fails all three tests for Unemployment rate (SA).

|  |  |
|---|---|
| Enter the model as | `yoy` — % change, year over year |
| Why | I(1) in levels; y/y is stationary and is the presentation convention |
| Series read as | index or price level (forced by --units level) |
| Order of integration | I(1) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | quarterly |
| History | 36.2 years (1990-01-01 → 2026-04-01, n=146) |

**Strengths**

- leads Total CPI inflation, y/y % by 1 periods (|ρ|=0.48)
- beats the AR benchmark for CPI-trim, y/y % at h=[1]
- beats the AR benchmark for Monthly real GDP by industry, y/y % at h=[1]
- leads Target for the overnight rate by 6 periods (|ρ|=0.46)
- beats the AR benchmark for Target for the overnight rate at h=[3, 6]

**Red flags**

- publication lag of 149 days limits nowcasting use
- 2.8% of observations are outliers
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
| Total CPI inflation, y/y % | yes — ρ=0.48 at lead 1 | no — best ratio 1.007 | yes — p=0.0125 at lag 7 | **PASS** |
| CPI-trim, y/y % | no — ρ=0.24 at lead 3 | yes — best ratio 0.974 (h=[1]) | yes — p=0.0001 at lag 1 | **PASS** |
| Monthly real GDP by industry, y/y % | no — ρ=0.99 at lead 0 | yes — best ratio 0.995 (h=[1]) | no — p=0.1540 at lag 1 | PASS (marginal) |
| Unemployment rate (SA) | no — ρ=0.46 at lead -4 | no — best ratio 1.024 | no — p=0.4899 at lag 12 | fail |
| Target for the overnight rate | yes — ρ=0.46 at lead 6 | yes — best ratio 0.925 (h=[3, 6]) | yes — p=0.0322 at lag 1 | **PASS** |

Passed 4 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** Canadian real GDP at market prices in chained 2017 dollars, quarterly, seasonally adjusted. Enters as growth; the model uses the annualised quarter-on-quarter rate.

**Channel.** Output growth is the demand side of the output gap without a potential-output assumption. With unemployment it lets a model separate supply shocks (output down, unemployment little changed, inflation up) from demand shocks (output and inflation down, unemployment up).

**Typical lead.** Demand feeds core inflation over 2 to 6 quarters; the Bank responds within a couple of decisions.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 1 quarter later (HAC t = 2.18, p = 0.030), which is the sign theory expects: faster growth closes the output gap and lifts pricing power.
- The correlation peaks with the variable 1 quarter ahead (ρ = 0.48), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.154 and 0.858 (latest 0.706) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 1 quarter later (HAC t = 2.40, p = 0.017), which is the sign theory expects: demand pressure feeds core inflation with a lag.
- The correlation peaks with the variable 3 quarters ahead (ρ = 0.24), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.692 and 0.637 (latest 0.637) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected +, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.088 at h=1), so the data say nothing reliable about direction. Theory expects a positive sign: quarterly and monthly GDP growth measure the same thing; growth is mildly persistent.
- The correlation peaks in the same period (ρ = 0.99): the variable moves with the target, which helps nowcast it more than forecast it.
- The 5-year rolling correlation stays between 0.908 and 1.0 (latest 0.986), so the relationship has held across regimes.

**Unemployment rate (SA)** (expected -, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.262 at h=12), so the data say nothing reliable about direction. Theory expects a negative sign: Okun's law: faster growth lowers unemployment.
- The correlation peaks with the target 4 quarters ahead (ρ = 0.46): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.961 and 0.475 (latest -0.259) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 6 quarters later (HAC t = 2.15, p = 0.032), which is the sign theory expects: the Bank tightens when growth runs above potential.
- The correlation peaks with the variable 6 quarters ahead (ρ = 0.46), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.666 and 0.784 (latest -0.624) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (% change, year over year), a shock fades by half in 1.8 quarters. Shocks are moderately persistent and play out within about a year.
- Its dynamics shift at COVID-19 shock (Chow test, 5%). Evidence from before the break may not describe today's economy, so lean on the post-break sample when defending the relationship.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 146 |
| Span | 1990-01-01 → 2026-04-01 |
| Frequency | quarterly (median gap 91.0 days) |
| Missing periods | 0 |
| Gaps | 0 |
| Duplicate dates | 0 |
| Longest flat run | 0 |
| Last observation | 2026-04-01 (2.0 periods ago) |
| Publication lag | 149 days |

## 2. Transform choice

Transforms defined for this series: `level`, `log`, `diff`, `log_diff`, `pct`, `saar`, `yoy`, `diff2`.

Analysis below uses **`yoy`** (% change, year over year).

## 3. Stationarity and order of integration

**I(1)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.9709 | no | 0.0100 | non-stationary (both tests agree) |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.000 |
| Trend strength | 0.996 |
| Seasonal dummy F-test p | 0.1443 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.682 |
| Shock half-life | 1.8 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0000 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 146 | 1,793,061.548 | 412,962.005 | 1,130,096.000 | 1,821,072.000 | 2,524,127.000 | -0.03 |
| pre-2020 | 120 | 1,669,340.108 | 342,219.732 | 1,130,096.000 | 1,719,439.500 | 2,255,354.000 | -0.11 |
| 2020-2021 | 8 | 2,191,733.500 | 102,363.211 | 1,968,126.000 | 2,216,629.000 | 2,307,224.000 | -1.32 |
| post-2022 | 18 | 2,440,683.611 | 59,501.782 | 2,331,146.000 | 2,437,010.500 | 2,524,127.000 | -0.20 |

### `yoy`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 142 | 2.229 | 2.485 | -12.242 | 2.468 | 12.893 | -1.30 |
| pre-2020 | 116 | 2.315 | 1.862 | -4.005 | 2.546 | 5.834 | -1.02 |
| 2020-2021 | 8 | 0.554 | 7.606 | -12.242 | 0.139 | 12.893 | -0.05 |
| post-2022 | 18 | 2.416 | 1.592 | 0.063 | 2.051 | 6.111 | 0.79 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

4 observations (2.82%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 2020-04-01 | -12.242 | -9.28 |
| 2021-04-01 | 12.893 | 6.57 |
| 2020-07-01 | -4.537 | -4.42 |
| 2009-07-01 | -4.005 | -4.08 |

CUSUM test on recursive residuals: p = 0.6279 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 2.42 | 0.0925 | no |
| COVID-19 shock | 4.04 | 0.0198 | yes |
| 2022 tightening cycle | 0.17 | 0.8421 | no |

**structural break indicated at: COVID-19 shock**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | 1 | 0.484 | 0.451 | 0.0125 | 1.0073 @ h=3 |
| CPI-trim, y/y % | 3 | 0.242 | 0.102 | 0.0001 | 0.9736 @ h=1 |
| Monthly real GDP by industry, y/y % | 0 | 0.995 | 0.995 | 0.1540 | 0.9954 @ h=1 |
| Unemployment rate (SA) | -4 | 0.458 | -0.291 | 0.4899 | 1.0235 @ h=12 |
| Target for the overnight rate | 6 | 0.457 | 0.089 | 0.0322 | 0.9255 @ h=6 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.48 (leads by 1 periods); Granger-causes at lag 7 (p=0.0125); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at quarterly frequency · 126 overlapping observations (1995-01-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.728 | 0.739 | 0.011 | 2.18 | 1.017 |
| 3 | 0.204 | 0.227 | 0.022 | 1.13 | 1.007 |
| 6 | 0.004 | 0.028 | 0.024 | -0.97 | 1.016 |
| 12 | 0.003 | 0.016 | 0.013 | -1.11 | 1.020 |

Rolling 5-year correlation ranges -0.154 to 0.858 (latest 0.706) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.24 (leads by 3 periods); Granger-causes at lag 1 (p=0.0001); beats the AR benchmark out-of-sample at h=[1]; relationship unstable over time

Source: Valet CPI_TRIM · aligned at quarterly frequency · 126 overlapping observations (1995-01-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.913 | 0.923 | 0.010 | 2.40 | 0.974 |
| 3 | 0.554 | 0.581 | 0.028 | 1.17 | 1.006 |
| 6 | 0.214 | 0.216 | 0.002 | -0.23 | 1.070 |
| 12 | 0.045 | 0.062 | 0.017 | -0.91 | 1.010 |

Rolling 5-year correlation ranges -0.692 to 0.637 (latest 0.637) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.99 (moves contemporaneously with periods); no Granger causality (best p=0.154); beats the AR benchmark out-of-sample at h=[1]; relationship stable

Source: StatCan v65201210 (36-10-0434-01) · aligned at quarterly frequency · 114 overlapping observations (1998-01-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.429 | 0.439 | 0.010 | -1.71 | 0.995 |
| 3 | 0.020 | 0.023 | 0.003 | -0.70 | 1.002 |
| 6 | 0.021 | 0.021 | 0.000 | -0.12 | 1.006 |
| 12 | 0.001 | 0.002 | 0.000 | 0.31 | 1.007 |

Rolling 5-year correlation ranges 0.908 to 1.0 (latest 0.986) — stable.


### Unemployment rate (SA)

peak |ρ| = 0.46 (lags by 4 periods); no Granger causality (best p=0.4899); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at quarterly frequency · 142 overlapping observations (1991-01-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.819 | 0.819 | 0.001 | -0.31 | 1.061 |
| 3 | 0.587 | 0.591 | 0.004 | -0.58 | 1.062 |
| 6 | 0.311 | 0.311 | 0.000 | -0.12 | 1.086 |
| 12 | 0.173 | 0.203 | 0.030 | 1.12 | 1.024 |

Rolling 5-year correlation ranges -0.961 to 0.475 (latest -0.259) — unstable.


### Target for the overnight rate

peak |ρ| = 0.46 (leads by 6 periods); Granger-causes at lag 1 (p=0.0322); beats the AR benchmark out-of-sample at h=[3, 6]; relationship unstable over time

Source: Valet V39079 · aligned at quarterly frequency · 69 overlapping observations (2009-04-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.935 | 0.940 | 0.004 | 1.63 | 1.006 |
| 3 | 0.616 | 0.655 | 0.040 | 1.68 | 0.976 |
| 6 | 0.158 | 0.333 | 0.175 | 2.15 | 0.925 |
| 12 | 0.000 | 0.017 | 0.017 | -0.62 | — |

Rolling 5-year correlation ranges -0.666 to 0.784 (latest -0.624) — unstable.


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
