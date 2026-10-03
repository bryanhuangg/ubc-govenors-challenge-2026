# EDA — PPI_DOMESTIC_MFG

*Generated 2026-10-03T10:20:15 · FRED · CANPPDMMINMEI*

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Target for the overnight rate, Total CPI inflation, y/y %, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 3 clear passes (Total CPI inflation, y/y %; CPI-trim, y/y %; Target for the overnight rate), 2 marginal passes (Monthly real GDP by industry, y/y %; Unemployment rate (SA)).

*Why:* Passes for 5 of 5 target(s). Strongest evidence is for Target for the overnight rate: it leads it by 12 months with |ρ| = 0.61, above the 0.3 floor; it beats the AR benchmark out of sample at h=[1, 3, 6, 12] (best RMSE ratio 0.692, a 30.8% gain); it Granger-causes it (p = 0.0000 at lag 1). Also a clear pass for Total CPI inflation, y/y %; CPI-trim, y/y %. Marginal for Monthly real GDP by industry, y/y %: the pass rests only on Granger, so it would not survive a stricter gate. Marginal for Unemployment rate (SA): the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate.

|  |  |
|---|---|
| Enter the model as | `yoy` — % change, year over year |
| Why | I(1) in levels; y/y is stationary and is the presentation convention |
| Series read as | index or price level (forced by --units index) |
| Order of integration | I(1) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | monthly |
| History | 32.9 years (1990-01-01 → 2022-12-01, n=396) |

**Strengths**

- leads Total CPI inflation, y/y % by 1 periods (|ρ|=0.75)
- beats the AR benchmark for Total CPI inflation, y/y % at h=[1, 3, 6, 12]
- leads CPI-trim, y/y % by 5 periods (|ρ|=0.72)
- beats the AR benchmark for CPI-trim, y/y % at h=[1, 3, 6, 12]
- beats the AR benchmark for Unemployment rate (SA) at h=[1, 3, 6]
- leads Target for the overnight rate by 12 periods (|ρ|=0.61)
- beats the AR benchmark for Target for the overnight rate at h=[1, 3, 6, 12]

**Red flags**

- last observation is 45.2 periods old — check if discontinued
- 3.9% of observations are outliers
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
| Total CPI inflation, y/y % | yes — ρ=0.75 at lead 1 | yes — best ratio 0.917 (h=[1, 3, 6, 12]) | yes — p=0.0000 at lag 1 | **PASS** |
| CPI-trim, y/y % | yes — ρ=0.72 at lead 5 | yes — best ratio 0.873 (h=[1, 3, 6, 12]) | yes — p=0.0000 at lag 1 | **PASS** |
| Monthly real GDP by industry, y/y % | no — ρ=0.55 at lead 0 | no — best ratio 1.002 | yes — p=0.0039 at lag 3 | PASS (marginal) |
| Unemployment rate (SA) | no — ρ=0.34 at lead -12 | yes — best ratio 0.996 (h=[1, 3, 6]) | yes — p=0.0182 at lag 1 | PASS (marginal) |
| Target for the overnight rate | yes — ρ=0.61 at lead 12 | yes — best ratio 0.692 (h=[1, 3, 6, 12]) | yes — p=0.0000 at lag 1 | **PASS** |

Passed 5 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** OECD measure of Canadian producer prices for manufacturing destined for the domestic market, monthly index on FRED.

**Channel.** Isolates the cost pressure facing domestic buyers, stripping out export pricing, so it is the cleaner input-cost measure for Canadian consumer prices.

**Typical lead.** 1 to 3 quarters to goods prices.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 1 month later (HAC t = 4.08, p = 0.000), which is the sign theory expects: domestic factory-gate prices pass to consumer goods prices.
- The correlation peaks with the variable 1 month ahead (ρ = 0.75), so it moves early enough to help a forecast.
- The 5-year rolling correlation moves between 0.182 and 0.943 (latest 0.765) without changing sign: the direction is stable, the strength is not.

**CPI-trim, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 1 month later (HAC t = 7.03, p = 0.000), which is the sign theory expects: cost pass-through reaches core goods with a lag.
- The correlation peaks with the variable 5 months ahead (ρ = 0.72), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.197 and 0.909 (latest 0.715) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected ?, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.261 at h=3), so the data say nothing reliable about direction.
- The correlation peaks in the same period (ρ = 0.55): the variable moves with the target, which helps nowcast it more than forecast it.
- The 5-year rolling correlation swings between -0.131 and 0.783 (latest 0.693) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected ?, observed -: ambiguous)

- A rise in the variable is followed by a lower target 1 month later (HAC t = -2.22, p = 0.027). Theory is ambiguous here: strong demand lowers unemployment while a cost shock raises it. The data side with the negative channel over this sample.
- The correlation peaks with the target 12 months ahead (ρ = 0.34): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.813 and 0.672 (latest -0.296) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 12 months later (HAC t = 3.57, p = 0.000), which is the sign theory expects: cost pressure that threatens to pass into consumer prices invites tightening.
- The correlation peaks with the variable 12 months ahead (ρ = 0.61), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.507 and 0.644 (latest -0.203) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (% change, year over year), a shock fades by half in 17.6 months (about 1.5 years). That is slow-moving: a shock today still matters well into a 3-year projection, and a VAR will need enough lags to carry it.
- Its dynamics shift at COVID-19 shock (Chow test, 5%). Evidence from before the break may not describe today's economy, so lean on the post-break sample when defending the relationship.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 396 |
| Span | 1990-01-01 → 2022-12-01 |
| Frequency | monthly (median gap 31.0 days) |
| Missing periods | 0 |
| Gaps | 0 |
| Duplicate dates | 0 |
| Longest flat run | 3 |
| Last observation | 2022-12-01 (45.2 periods ago) |
| Publication lag | — |

## 2. Transform choice

Transforms defined for this series: `level`, `log`, `diff`, `log_diff`, `pct`, `saar`, `yoy`, `diff2`.

Analysis below uses **`yoy`** (% change, year over year).

## 3. Stationarity and order of integration

**I(1)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.9963 | no | 0.0100 | non-stationary (both tests agree) |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.133 |
| Trend strength | 0.992 |
| Seasonal dummy F-test p | 0.0011 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.961 |
| Shock half-life | 17.6 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0000 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 396 | 88.861 | 16.363 | 62.737 | 87.010 | 141.584 | 0.68 |
| pre-2020 | 360 | 85.617 | 12.733 | 62.737 | 85.249 | 108.402 | -0.07 |
| 2020-2021 | 24 | 113.653 | 8.277 | 103.494 | 110.109 | 126.114 | 0.30 |
| post-2022 | 12 | 136.579 | 3.318 | 129.421 | 137.103 | 141.584 | -0.57 |

### `yoy`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 384 | 2.454 | 4.171 | -7.143 | 1.645 | 18.132 | 1.36 |
| pre-2020 | 348 | 1.797 | 3.005 | -7.143 | 1.415 | 10.377 | 0.27 |
| 2020-2021 | 24 | 6.732 | 7.996 | -4.433 | 3.200 | 17.347 | 0.19 |
| post-2022 | 12 | 12.953 | 3.667 | 7.614 | 13.043 | 18.132 | -0.03 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

15 observations (3.91%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 2022-03-01 | 18.132 | 5.86 |
| 2021-06-01 | 17.347 | 5.58 |
| 2021-05-01 | 17.263 | 5.55 |
| 2022-04-01 | 17.040 | 5.47 |
| 2021-11-01 | 17.015 | 5.46 |
| 2021-10-01 | 16.551 | 5.30 |
| 2022-01-01 | 16.299 | 5.21 |
| 2021-07-01 | 16.044 | 5.12 |
| 2022-02-01 | 16.015 | 5.11 |
| 2021-12-01 | 15.769 | 5.02 |
| 2022-05-01 | 15.592 | 4.96 |
| 2021-09-01 | 15.079 | 4.77 |

CUSUM test on recursive residuals: p = 0.4004 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 0.14 | 0.8670 | no |
| COVID-19 shock | 3.67 | 0.0265 | yes |
| 2022 tightening cycle | 1.15 | 0.3176 | no |

**structural break indicated at: COVID-19 shock**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | 1 | 0.749 | 0.730 | 0.0000 | 0.9171 @ h=12 |
| CPI-trim, y/y % | 5 | 0.721 | 0.613 | 0.0000 | 0.8726 @ h=3 |
| Monthly real GDP by industry, y/y % | 0 | 0.546 | 0.546 | 0.0039 | 1.0016 @ h=3 |
| Unemployment rate (SA) | -12 | 0.343 | -0.187 | 0.0182 | 0.9957 @ h=6 |
| Target for the overnight rate | 12 | 0.615 | 0.091 | 0.0000 | 0.692 @ h=12 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.75 (leads by 1 periods); Granger-causes at lag 1 (p=0.0); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at monthly frequency · 336 overlapping observations (1995-01-01 → 2022-12-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.890 | 0.897 | 0.007 | 4.08 | 0.976 |
| 3 | 0.659 | 0.695 | 0.036 | 3.69 | 0.954 |
| 6 | 0.376 | 0.466 | 0.089 | 2.81 | 0.930 |
| 12 | 0.048 | 0.214 | 0.166 | 1.82 | 0.917 |

Rolling 5-year correlation ranges 0.182 to 0.943 (latest 0.765) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.72 (leads by 5 periods); Granger-causes at lag 1 (p=0.0); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: Valet CPI_TRIM · aligned at monthly frequency · 336 overlapping observations (1995-01-01 → 2022-12-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.971 | 0.975 | 0.004 | 7.03 | 0.937 |
| 3 | 0.898 | 0.925 | 0.026 | 5.68 | 0.873 |
| 6 | 0.716 | 0.787 | 0.071 | 3.68 | 0.873 |
| 12 | 0.360 | 0.456 | 0.095 | 1.74 | 0.930 |

Rolling 5-year correlation ranges -0.197 to 0.909 (latest 0.715) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.55 (moves contemporaneously with periods); Granger-causes at lag 3 (p=0.0039); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at monthly frequency · 300 overlapping observations (1998-01-01 → 2022-12-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.774 | 0.775 | 0.002 | 0.98 | 1.007 |
| 3 | 0.318 | 0.327 | 0.009 | 1.12 | 1.002 |
| 6 | 0.124 | 0.125 | 0.001 | 0.27 | 1.011 |
| 12 | 0.028 | 0.032 | 0.004 | 0.40 | 1.021 |

Rolling 5-year correlation ranges -0.131 to 0.783 (latest 0.693) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.34 (lags by 12 periods); Granger-causes at lag 1 (p=0.0182); beats the AR benchmark out-of-sample at h=[1, 3, 6]; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at monthly frequency · 384 overlapping observations (1991-01-01 → 2022-12-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.947 | 0.948 | 0.001 | -2.22 | 0.997 |
| 3 | 0.782 | 0.786 | 0.004 | -2.13 | 0.996 |
| 6 | 0.647 | 0.659 | 0.011 | -1.76 | 0.996 |
| 12 | 0.459 | 0.482 | 0.023 | -1.53 | 1.002 |

Rolling 5-year correlation ranges -0.813 to 0.672 (latest -0.296) — unstable.


### Target for the overnight rate

peak |ρ| = 0.61 (leads by 12 periods); Granger-causes at lag 1 (p=0.0); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: Valet V39079 · aligned at monthly frequency · 165 overlapping observations (2009-04-01 → 2022-12-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.963 | 0.968 | 0.005 | 3.10 | 0.935 |
| 3 | 0.802 | 0.843 | 0.041 | 2.40 | 0.899 |
| 6 | 0.521 | 0.678 | 0.157 | 2.30 | 0.832 |
| 12 | 0.161 | 0.610 | 0.449 | 3.57 | 0.692 |

Rolling 5-year correlation ranges -0.507 to 0.644 (latest -0.203) — unstable.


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
