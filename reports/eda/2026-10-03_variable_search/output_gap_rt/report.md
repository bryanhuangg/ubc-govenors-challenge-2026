# EDA — OUTPUT_GAP_RT

*Generated 2026-10-03T10:17:16 · Bank of Canada Valet · INDINF_OUTGAPR_Q*

> Historical MPR output gap (%)

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Target for the overnight rate, Total CPI inflation, y/y %, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 3 clear passes (Total CPI inflation, y/y %; Monthly real GDP by industry, y/y %; Target for the overnight rate), 2 marginal passes (CPI-trim, y/y %; Unemployment rate (SA)).

*Why:* Passes for 5 of 5 target(s). Strongest evidence is for Total CPI inflation, y/y %: it leads it by 3 quarters with |ρ| = 0.37, above the 0.3 floor; it Granger-causes it (p = 0.0081 at lag 1). Also a clear pass for Monthly real GDP by industry, y/y %; Target for the overnight rate. Marginal for CPI-trim, y/y %: the pass rests only on Granger, so it would not survive a stricter gate. Marginal for Unemployment rate (SA): the pass rests only on Granger, so it would not survive a stricter gate.

|  |  |
|---|---|
| Enter the model as | `diff` — first difference |
| Why | already expressed as a rate and I(1) in levels; the first difference is the change in percentage points, which is how the Bank discusses it |
| Series read as | percent (forced by --units percent) |
| Order of integration | I(1) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | quarterly |
| History | 14.5 years (2011-07-01 → 2026-01-01, n=59) |

**Strengths**

- leads Total CPI inflation, y/y % by 3 periods (|ρ|=0.37)
- leads Monthly real GDP by industry, y/y % by 1 periods (|ρ|=0.51)
- leads Target for the overnight rate by 8 periods (|ρ|=0.32)

**Red flags**

- 5.2% of observations are outliers

### How this verdict was reached

A variable passes for a target when ANY of the three tests below holds. Passing at least one target gives KEEP, passing none gives WEAK, and a correlation above 0.9 with something already on the shortlist downgrades KEEP to KEEP ONE.

| Test | Passes when | Threshold set in |
|---|---|---|
| Leads the target | peak \|correlation\| >= 0.3 at a positive lead | config.LEAD_CORR |
| Beats the AR benchmark | out-of-sample RMSE ratio < 1.0 at one or more horizons | relationships.oos_gain (fixed at 1.0) |
| Granger causality | lowest p-value across the tested lags < 0.05 | relationships.granger (fixed at 0.05) |

| Target | Leads | Beats AR benchmark | Granger | Result |
|---|---|---|---|---|
| Total CPI inflation, y/y % | yes — ρ=0.37 at lead 3 | no — | yes — p=0.0081 at lag 1 | **PASS** |
| CPI-trim, y/y % | no — ρ=0.28 at lead 3 | no — | yes — p=0.0060 at lag 8 | PASS (marginal) |
| Monthly real GDP by industry, y/y % | yes — ρ=0.51 at lead 1 | no — | yes — p=0.0000 at lag 3 | **PASS** |
| Unemployment rate (SA) | no — ρ=0.42 at lead -1 | no — | yes — p=0.0031 at lag 2 | PASS (marginal) |
| Target for the overnight rate | yes — ρ=0.32 at lead 8 | no — | no — p=0.2256 at lag 8 | **PASS** |

Passed 5 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** The output gap as the Bank estimated it at the time, taken from each successive MPR without revision. Quarterly from 2011Q3.

**Channel.** Same channel as the current estimate, but this is what the Bank actually saw when it set policy, so it is the honest version for a reaction function and for real-time forecasting.

**Typical lead.** As for the current estimate, 2 to 6 quarters to core inflation.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected +, observed -: contradicts)

- A rise in the variable is followed by a lower target 12 quarters later (HAC t = -2.19, p = 0.029). **Counter-intuitive:** theory expects a positive sign (excess demand lets firms raise prices). The usual explanation: real-time gaps are revised a lot, so the signal is noisier than the final-vintage series. Expect a Q&A question on this.
- The correlation peaks with the variable 3 quarters ahead (ρ = 0.37), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.159 and 0.536 (latest 0.311) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected +, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.069 at h=1), so the data say nothing reliable about direction. Theory expects a positive sign: core inflation responds to domestic excess demand.
- The correlation peaks with the variable 3 quarters ahead (ρ = 0.28), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.343 and 0.287 (latest 0.155) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected ?, observed +: ambiguous)

- A rise in the variable is followed by a higher target 3 quarters later (HAC t = 3.76, p = 0.000). Theory is ambiguous here: momentum (positive) against mean reversion of the gap (negative). The data side with the positive channel over this sample.
- The correlation peaks with the variable 1 quarter ahead (ρ = 0.51), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.182 and 0.883 (latest 0.381) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected -, observed -: matches)

- A rise in the variable is followed by a lower target 6 quarters later (HAC t = -2.84, p = 0.004), which is the sign theory expects: excess demand draws down unemployment (Okun's law).
- The correlation peaks with the target 1 quarter ahead (ρ = 0.42): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.801 and 0.559 (latest 0.108) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.104 at h=6), so the data say nothing reliable about direction. Theory expects a positive sign: this is the gap the Bank reacted to, so it should track the policy rate better than any revised estimate.
- The correlation peaks with the variable 8 quarters ahead (ρ = 0.32), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.692 and 0.13 (latest -0.625) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (first difference), a shock fades by half in 0.2 quarters. That is fast: period-to-period moves are mostly noise, and the information is in the cumulated change, not the latest print.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 59 |
| Span | 2011-07-01 → 2026-01-01 |
| Frequency | quarterly (median gap 92.0 days) |
| Missing periods | 0 |
| Gaps | 0 |
| Duplicate dates | 0 |
| Longest flat run | 1 |
| Last observation | 2026-01-01 (3.0 periods ago) |
| Publication lag | — |

## 2. Transform choice

Transforms defined for this series: `level`, `diff`, `pct`, `yoy`, `diff2`.

Analysis below uses **`diff`** (first difference).

## 3. Stationarity and order of integration

**I(1)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.0631 | no | 0.1000 | conflicting (ADF says unit root, KPSS says stationary) — treat as borderline |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.059 |
| Trend strength | 0.634 |
| Seasonal dummy F-test p | 0.1876 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.011 |
| Shock half-life | 0.2 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.6375 |
| Serially correlated | no |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 59 | -0.954 | 1.178 | -6.400 | -0.900 | 1.100 | -1.99 |
| pre-2020 | 34 | -0.806 | 0.478 | -1.800 | -0.800 | -0.100 | -0.12 |
| 2020-2021 | 8 | -2.950 | 1.791 | -6.400 | -2.650 | -0.300 | -0.58 |
| post-2022 | 17 | -0.312 | 0.824 | -1.300 | -0.500 | 1.100 | 0.45 |

### `diff`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 58 | -0.009 | 0.826 | -4.200 | 0.000 | 2.500 | -1.86 |
| pre-2020 | 33 | 0.015 | 0.354 | -0.700 | 0.000 | 0.700 | 0.18 |
| 2020-2021 | 8 | 0.000 | 2.132 | -4.200 | 0.550 | 2.500 | -0.94 |
| post-2022 | 17 | -0.059 | 0.432 | -0.800 | 0.100 | 0.600 | -0.12 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

3 observations (5.17%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 2020-04-01 | -4.200 | -9.44 |
| 2020-07-01 | 2.500 | 5.62 |
| 2020-01-01 | -1.900 | -4.27 |

CUSUM test on recursive residuals: p = 0.4810 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | not enough observations on one side of the break |  |  |
| COVID-19 shock | 0.15 | 0.8644 | no |
| 2022 tightening cycle | 0.24 | 0.7839 | no |

**no break detected at the tested dates**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | 3 | 0.371 | 0.169 | 0.0081 | — |
| CPI-trim, y/y % | 3 | 0.281 | 0.084 | 0.0060 | — |
| Monthly real GDP by industry, y/y % | 1 | 0.508 | 0.457 | 0.0000 | — |
| Unemployment rate (SA) | -1 | 0.421 | -0.286 | 0.0031 | — |
| Target for the overnight rate | 8 | 0.319 | -0.148 | 0.2256 | — |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.37 (leads by 3 periods); Granger-causes at lag 1 (p=0.0081); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at quarterly frequency · 58 overlapping observations (2011-10-01 → 2026-01-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.830 | 0.850 | 0.019 | 1.97 | — |
| 3 | 0.343 | 0.418 | 0.075 | 1.85 | — |
| 6 | 0.011 | 0.021 | 0.010 | 0.60 | — |
| 12 | 0.001 | 0.017 | 0.017 | -2.19 | — |

Rolling 5-year correlation ranges -0.159 to 0.536 (latest 0.311) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.28 (leads by 3 periods); Granger-causes at lag 8 (p=0.006); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet CPI_TRIM · aligned at quarterly frequency · 58 overlapping observations (2011-10-01 → 2026-01-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.918 | 0.926 | 0.009 | 1.82 | — |
| 3 | 0.550 | 0.598 | 0.048 | 1.48 | — |
| 6 | 0.176 | 0.182 | 0.006 | 0.53 | — |
| 12 | 0.035 | 0.050 | 0.015 | -1.58 | — |

Rolling 5-year correlation ranges -0.343 to 0.287 (latest 0.155) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.51 (leads by 1 periods); Granger-causes at lag 3 (p=0.0); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at quarterly frequency · 58 overlapping observations (2011-10-01 → 2026-01-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.284 | 0.373 | 0.089 | 1.23 | — |
| 3 | 0.000 | 0.203 | 0.203 | 3.76 | — |
| 6 | 0.054 | 0.056 | 0.002 | 0.96 | — |
| 12 | 0.003 | 0.006 | 0.004 | -1.10 | — |

Rolling 5-year correlation ranges -0.182 to 0.883 (latest 0.381) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.42 (lags by 1 periods); Granger-causes at lag 2 (p=0.0031); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at quarterly frequency · 58 overlapping observations (2011-10-01 → 2026-01-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.437 | 0.470 | 0.033 | -0.91 | — |
| 3 | 0.072 | 0.094 | 0.021 | -1.37 | — |
| 6 | 0.052 | 0.114 | 0.062 | -2.84 | — |
| 12 | 0.044 | 0.055 | 0.011 | 1.12 | — |

Rolling 5-year correlation ranges -0.801 to 0.559 (latest 0.108) — unstable.


### Target for the overnight rate

peak |ρ| = 0.32 (leads by 8 periods); no Granger causality (best p=0.2256); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet V39079 · aligned at quarterly frequency · 58 overlapping observations (2011-10-01 → 2026-01-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.932 | 0.934 | 0.002 | 1.13 | — |
| 3 | 0.598 | 0.615 | 0.017 | 1.32 | — |
| 6 | 0.137 | 0.209 | 0.072 | 1.63 | — |
| 12 | 0.004 | 0.004 | 0.000 | 0.00 | — |

Rolling 5-year correlation ranges -0.692 to 0.13 (latest -0.625) — unstable.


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
