# EDA — BOS_HIRING

*Generated 2026-10-03T10:26:49 · Bank of Canada Valet · BOS_EMPLOYMENT_MAGNITUDE*

> Magnitude of change in future employment level - Compared with today, do you expect your firm’s number of employees over the next 12 months to be higher, lower or about the same?

## Verdict

**KEEP — informative for: Target for the overnight rate**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 1 clear pass (Target for the overnight rate), 4 fails (Total CPI inflation, y/y %; CPI-trim, y/y %; Monthly real GDP by industry, y/y %; Unemployment rate (SA)).

*Why:* Passes for 1 of 5 target(s). Strongest evidence is for Target for the overnight rate: it leads it by 2 quarters with |ρ| = 0.30, above the 0.3 floor. Fails all three tests for Total CPI inflation, y/y %; CPI-trim, y/y %; Monthly real GDP by industry, y/y %; Unemployment rate (SA).

|  |  |
|---|---|
| Enter the model as | `diff` — first difference |
| Why | already expressed as a rate and I(1) in levels; the first difference is the change in percentage points, which is how the Bank discusses it |
| Series read as | percent (forced by --units percent) |
| Order of integration | I(1) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | quarterly |
| History | 9.2 years (2017-01-01 → 2026-04-01, n=38) |

**Strengths**

- leads Target for the overnight rate by 2 periods (|ρ|=0.30)

**Red flags**

- only 9.2 years of history — thin for a 3-year projection

### How this verdict was reached

A variable passes for a target when ANY of the three tests below holds. Passing at least one target gives KEEP, passing none gives WEAK, and a correlation above 0.9 with something already on the shortlist downgrades KEEP to KEEP ONE.

| Test | Passes when | Threshold set in |
|---|---|---|
| Leads the target | peak \|correlation\| >= 0.3 at a positive lead | config.LEAD_CORR |
| Beats the AR benchmark | out-of-sample RMSE ratio < 1.0 at one or more horizons | relationships.oos_gain (fixed at 1.0) |
| Granger causality | lowest p-value across the tested lags < 0.05 | relationships.granger (fixed at 0.05) |

| Target | Leads | Beats AR benchmark | Granger | Result |
|---|---|---|---|---|
| Total CPI inflation, y/y % | no — ρ=-0.43 at lead -2 | no — | no — | fail |
| CPI-trim, y/y % | no — ρ=-0.36 at lead -2 | no — | no — | fail |
| Monthly real GDP by industry, y/y % | no — ρ=-0.36 at lead -3 | no — | no — | fail |
| Unemployment rate (SA) | no — ρ=0.54 at lead -2 | no — | no — | fail |
| Target for the overnight rate | yes — ρ=-0.30 at lead 2 | no — | no — | **PASS** |

Passed 1 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** Double-weighted balance of opinion on expected employment at the firm over the next year, from the Business Outlook Survey. On Valet only from 2017; the longer national hiring-intentions series is on the BOS data page.

**Channel.** Hiring plans lead actual employment by a quarter or two, so this is the earliest read on labour demand. Too short a sample here to carry a model slot; screened to record that.

**Typical lead.** Leads employment by 1 to 2 quarters, wages by 2 to 3.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 3 quarters later (HAC t = 2.57, p = 0.010), which is the sign theory expects: hiring plans signal demand and coming wage pressure.
- The correlation peaks with the target 2 quarters ahead (ρ = -0.43): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.412 and 0.044 (latest -0.35) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 6 quarters later (HAC t = 2.47, p = 0.014), which is the sign theory expects: hiring plans feed wages and core inflation with a lag.
- The correlation peaks with the target 2 quarters ahead (ρ = -0.36): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.504 and 0.066 (latest -0.415) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 3 quarters later (HAC t = 2.21, p = 0.027), which is the sign theory expects: firms hire when they expect sales to grow.
- The correlation peaks with the target 3 quarters ahead (ρ = -0.36): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.114 and 0.365 (latest -0.114) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected -, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.408 at h=3), so the data say nothing reliable about direction. Theory expects a negative sign: hiring plans become hiring.
- The correlation peaks with the target 2 quarters ahead (ρ = 0.54): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation stays between 0.049 and 0.55 (latest 0.339), so the relationship has held across regimes.

**Target for the overnight rate** (expected +, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.159 at h=1), so the data say nothing reliable about direction. Theory expects a positive sign: the Bank reads hiring intentions as demand pressure.
- The correlation peaks with the variable 2 quarters ahead (ρ = -0.30), so it moves early enough to help a forecast.
- The 5-year rolling correlation stays between -0.537 and -0.136 (latest -0.136), so the relationship has held across regimes.

### What the diagnostics mean

- In the form it enters the model (first difference), a shock fades by half in 0.4 quarters. That is fast: period-to-period moves are mostly noise, and the information is in the cumulated change, not the latest print.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 38 |
| Span | 2017-01-01 → 2026-04-01 |
| Frequency | quarterly (median gap 91.0 days) |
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
| `level` | 0.2539 | no | 0.1000 | conflicting (ADF says unit root, KPSS says stationary) — treat as borderline |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.006 |
| Trend strength | 0.729 |
| Seasonal dummy F-test p | 0.4976 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | -0.154 |
| Shock half-life | 0.4 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.5673 |
| Serially correlated | no |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 38 | 51.474 | 21.100 | 22.000 | 48.000 | 111.000 | 0.83 |
| pre-2020 | 12 | 54.917 | 8.229 | 46.000 | 53.000 | 75.000 | 1.17 |
| 2020-2021 | 8 | 61.875 | 30.847 | 22.000 | 62.000 | 111.000 | 0.18 |
| post-2022 | 18 | 44.556 | 20.578 | 23.000 | 42.500 | 92.000 | 1.22 |

### `diff`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 37 | -0.432 | 14.055 | -29.000 | 0.000 | 33.000 | 0.21 |
| pre-2020 | 11 | -1.182 | 11.703 | -29.000 | 2.000 | 14.000 | -1.12 |
| 2020-2021 | 8 | 7.875 | 18.003 | -16.000 | 4.000 | 33.000 | 0.14 |
| post-2022 | 18 | -3.667 | 12.663 | -26.000 | -2.000 | 22.000 | 0.03 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

0 observations (0.00%) exceed a robust z-score of 4.0 using median/MAD.

CUSUM test on recursive residuals: p = 0.7734 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | not enough observations on one side of the break |  |  |
| COVID-19 shock | 0.70 | 0.5043 | no |
| 2022 tightening cycle | 0.54 | 0.5871 | no |

**no break detected at the tested dates**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | -2 | -0.428 | -0.229 | — | — |
| CPI-trim, y/y % | -2 | -0.360 | -0.246 | — | — |
| Monthly real GDP by industry, y/y % | -3 | -0.360 | 0.134 | — | — |
| Unemployment rate (SA) | -2 | 0.541 | 0.145 | — | — |
| Target for the overnight rate | 2 | -0.304 | -0.204 | — | — |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.43 (lags by 2 periods); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at quarterly frequency · 37 overlapping observations (2017-04-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.817 | 0.829 | 0.012 | 1.88 | — |
| 3 | 0.268 | 0.375 | 0.107 | 2.57 | — |
| 6 | 0.009 | 0.088 | 0.079 | 1.80 | — |
| 12 | only 26 usable observations |  |  |  |  |

Rolling 5-year correlation ranges -0.412 to 0.044 (latest -0.35) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.36 (lags by 2 periods); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet CPI_TRIM · aligned at quarterly frequency · 37 overlapping observations (2017-04-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.893 | 0.895 | 0.002 | 0.80 | — |
| 3 | 0.407 | 0.491 | 0.084 | 2.38 | — |
| 6 | 0.025 | 0.161 | 0.136 | 2.47 | — |
| 12 | only 26 usable observations |  |  |  |  |

Rolling 5-year correlation ranges -0.504 to 0.066 (latest -0.415) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.36 (lags by 3 periods); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at quarterly frequency · 37 overlapping observations (2017-04-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.275 | 0.276 | 0.001 | 0.37 | — |
| 3 | 0.000 | 0.090 | 0.090 | 2.21 | — |
| 6 | 0.045 | 0.055 | 0.010 | 1.14 | — |
| 12 | only 26 usable observations |  |  |  |  |

Rolling 5-year correlation ranges -0.114 to 0.365 (latest -0.114) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.54 (lags by 2 periods); does not beat the AR benchmark out-of-sample; relationship stable

Source: StatCan v2062815 (14-10-0287-01) · aligned at quarterly frequency · 37 overlapping observations (2017-04-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.412 | 0.412 | 0.001 | -0.27 | — |
| 3 | 0.057 | 0.062 | 0.005 | -0.83 | — |
| 6 | 0.073 | 0.075 | 0.002 | -0.38 | — |
| 12 | only 26 usable observations |  |  |  |  |

Rolling 5-year correlation ranges 0.049 to 0.55 (latest 0.339) — stable.


### Target for the overnight rate

peak |ρ| = 0.30 (leads by 2 periods); does not beat the AR benchmark out-of-sample; relationship stable

Source: Valet V39079 · aligned at quarterly frequency · 37 overlapping observations (2017-04-01 → 2026-04-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.915 | 0.919 | 0.004 | -1.41 | — |
| 3 | 0.509 | 0.525 | 0.016 | -1.11 | — |
| 6 | 0.043 | 0.045 | 0.003 | -0.37 | — |
| 12 | only 27 usable observations |  |  |  |  |

Rolling 5-year correlation ranges -0.537 to -0.136 (latest -0.136) — stable.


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
