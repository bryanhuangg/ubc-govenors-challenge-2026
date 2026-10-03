# EDA — BRENT

*Generated 2026-10-03T10:21:55 · helpers.data.brent*

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Target for the overnight rate, Total CPI inflation, y/y %, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 3 clear passes (Total CPI inflation, y/y %; CPI-trim, y/y %; Target for the overnight rate), 2 marginal passes (Monthly real GDP by industry, y/y %; Unemployment rate (SA)).

*Why:* Passes for 5 of 5 target(s). Strongest evidence is for CPI-trim, y/y %: it leads it by 11 months with |ρ| = 0.34, above the 0.3 floor; it beats the AR benchmark out of sample at h=[1, 3, 6, 12] (best RMSE ratio 0.932, a 6.8% gain); it Granger-causes it (p = 0.0000 at lag 1). Also a clear pass for Total CPI inflation, y/y %; Target for the overnight rate. Marginal for Monthly real GDP by industry, y/y %: the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate. Marginal for Unemployment rate (SA): the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate.

|  |  |
|---|---|
| Enter the model as | `yoy` — % change, year over year |
| Why | I(1) in levels; y/y is stationary and is the presentation convention |
| Series read as | index or price level (forced by --units price) |
| Order of integration | I(1) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | monthly |
| History | 36.6 years (1990-01-01 → 2026-08-01, n=440) |

**Strengths**

- leads Total CPI inflation, y/y % by 1 periods (|ρ|=0.49)
- beats the AR benchmark for Total CPI inflation, y/y % at h=[1, 3, 6, 12]
- leads CPI-trim, y/y % by 11 periods (|ρ|=0.34)
- beats the AR benchmark for CPI-trim, y/y % at h=[1, 3, 6, 12]
- beats the AR benchmark for Monthly real GDP by industry, y/y % at h=[1, 3, 6]
- beats the AR benchmark for Unemployment rate (SA) at h=[1, 3, 6, 12]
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
| Total CPI inflation, y/y % | yes — ρ=0.49 at lead 1 | yes — best ratio 0.971 (h=[1, 3, 6, 12]) | yes — p=0.0000 at lag 1 | **PASS** |
| CPI-trim, y/y % | yes — ρ=0.34 at lead 11 | yes — best ratio 0.932 (h=[1, 3, 6, 12]) | yes — p=0.0000 at lag 1 | **PASS** |
| Monthly real GDP by industry, y/y % | no — ρ=0.61 at lead 0 | yes — best ratio 0.986 (h=[1, 3, 6]) | yes — p=0.0020 at lag 1 | PASS (marginal) |
| Unemployment rate (SA) | no — ρ=-0.30 at lead 8 | yes — best ratio 0.989 (h=[1, 3, 6, 12]) | yes — p=0.0072 at lag 1 | PASS (marginal) |
| Target for the overnight rate | no — ρ=-0.31 at lead -8 | yes — best ratio 0.900 (h=[1, 3, 6, 12]) | yes — p=0.0004 at lag 1 | **PASS** |

Passed 5 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** Europe Brent spot price, monthly average in US dollars per barrel, from the EIA, 1987 onward. Enters as year-over-year growth.

**Channel.** The global oil price. For Canada it is a terms-of-trade shock: higher oil raises national income, energy investment and the dollar, while lifting gasoline and transport costs that feed headline CPI directly and core slowly.

**Typical lead.** Gasoline moves headline within the month; the core and activity effects take 2 to 6 quarters.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 1 month later (HAC t = 4.24, p = 0.000), which is the sign theory expects: gasoline and fuel are in the CPI basket and move with crude within weeks.
- The correlation peaks with the variable 1 month ahead (ρ = 0.49), so it moves early enough to help a forecast.
- The 5-year rolling correlation stays between 0.227 and 0.802 (latest 0.56), so the relationship has held across regimes.

**CPI-trim, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 1 month later (HAC t = 4.15, p = 0.000), which is the sign theory expects: energy costs pass into transport, food and goods prices over the following year.
- The correlation peaks with the variable 11 months ahead (ρ = 0.34), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.518 and 0.664 (latest 0.271) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 3 months later (HAC t = 2.96, p = 0.003), which is the sign theory expects: Canada is a net oil exporter, so higher prices raise income and energy investment.
- The correlation peaks in the same period (ρ = 0.61): the variable moves with the target, which helps nowcast it more than forecast it.
- The 5-year rolling correlation swings between -0.099 and 0.924 (latest 0.704) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected -, observed -: matches)

- A rise in the variable is followed by a lower target 3 months later (HAC t = -2.50, p = 0.012), which is the sign theory expects: energy investment and the income it generates lower unemployment, mainly in the producing provinces.
- The correlation peaks with the variable 8 months ahead (ρ = -0.30), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.667 and 0.808 (latest -0.104) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 1 month later (HAC t = 2.44, p = 0.015), which is the sign theory expects: an oil-driven rise in headline inflation and income brings tightening.
- The correlation peaks with the target 8 months ahead (ρ = -0.31): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.768 and 0.701 (latest -0.723) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (% change, year over year), a shock fades by half in 6.1 months. Shocks are moderately persistent and play out within about a year.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 440 |
| Span | 1990-01-01 → 2026-08-01 |
| Frequency | monthly (median gap 31.0 days) |
| Missing periods | 0 |
| Gaps | 0 |
| Duplicate dates | 0 |
| Longest flat run | 0 |
| Last observation | 2026-08-01 (2.0 periods ago) |
| Publication lag | — |

## 2. Transform choice

Transforms defined for this series: `level`, `log`, `diff`, `log_diff`, `pct`, `saar`, `yoy`, `diff2`.

Analysis below uses **`yoy`** (% change, year over year).

## 3. Stationarity and order of integration

**I(1)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.2129 | no | 0.0100 | non-stationary (both tests agree) |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.000 |
| Trend strength | 0.903 |
| Seasonal dummy F-test p | 0.1973 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.893 |
| Shock half-life | 6.1 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0000 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 440 | 54.003 | 32.602 | 9.820 | 51.790 | 132.720 | 0.44 |
| pre-2020 | 360 | 49.146 | 32.865 | 9.820 | 39.775 | 132.720 | 0.75 |
| 2020-2021 | 24 | 56.218 | 17.799 | 18.380 | 58.970 | 83.540 | -0.31 |
| post-2022 | 56 | 84.282 | 14.531 | 62.540 | 82.375 | 122.710 | 0.85 |

### `yoy`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 428 | 9.846 | 38.563 | -74.196 | 2.289 | 252.612 | 1.28 |
| pre-2020 | 348 | 9.255 | 35.503 | -56.065 | 3.457 | 170.497 | 0.85 |
| 2020-2021 | 24 | 25.829 | 78.003 | -74.196 | -2.920 | 252.612 | 1.05 |
| post-2022 | 56 | 6.671 | 30.402 | -39.011 | -3.495 | 79.254 | 0.92 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

5 observations (1.17%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 2021-04-01 | 252.612 | 8.15 |
| 2000-02-01 | 170.497 | 5.48 |
| 1999-12-01 | 159.369 | 5.11 |
| 2021-05-01 | 133.254 | 4.26 |
| 2000-01-01 | 129.613 | 4.15 |

CUSUM test on recursive residuals: p = 0.9113 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 0.83 | 0.4361 | no |
| COVID-19 shock | 1.83 | 0.1615 | no |
| 2022 tightening cycle | 0.13 | 0.8762 | no |

**no break detected at the tested dates**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | 1 | 0.493 | 0.450 | 0.0000 | 0.9707 @ h=6 |
| CPI-trim, y/y % | 11 | 0.336 | 0.099 | 0.0000 | 0.9323 @ h=6 |
| Monthly real GDP by industry, y/y % | 0 | 0.611 | 0.611 | 0.0020 | 0.9863 @ h=3 |
| Unemployment rate (SA) | 8 | -0.295 | -0.240 | 0.0072 | 0.9886 @ h=6 |
| Target for the overnight rate | -8 | -0.307 | -0.156 | 0.0004 | 0.9004 @ h=12 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.49 (leads by 1 periods); Granger-causes at lag 1 (p=0.0); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship stable

Source: Valet STATIC_TOTALCPICHANGE · aligned at monthly frequency · 380 overlapping observations (1995-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.887 | 0.893 | 0.006 | 4.24 | 0.988 |
| 3 | 0.654 | 0.672 | 0.019 | 3.90 | 0.988 |
| 6 | 0.379 | 0.425 | 0.046 | 3.48 | 0.971 |
| 12 | 0.047 | 0.097 | 0.050 | 1.61 | 0.977 |

Rolling 5-year correlation ranges 0.227 to 0.802 (latest 0.56) — stable.


### CPI-trim, y/y %

peak |ρ| = 0.34 (leads by 11 periods); Granger-causes at lag 1 (p=0.0); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: Valet CPI_TRIM · aligned at monthly frequency · 380 overlapping observations (1995-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.971 | 0.973 | 0.002 | 4.15 | 0.978 |
| 3 | 0.897 | 0.909 | 0.012 | 3.80 | 0.943 |
| 6 | 0.724 | 0.760 | 0.036 | 3.10 | 0.932 |
| 12 | 0.384 | 0.454 | 0.070 | 2.15 | 0.947 |

Rolling 5-year correlation ranges -0.518 to 0.664 (latest 0.271) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.61 (moves contemporaneously with periods); Granger-causes at lag 1 (p=0.002); beats the AR benchmark out-of-sample at h=[1, 3, 6]; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at monthly frequency · 343 overlapping observations (1998-01-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.774 | 0.780 | 0.006 | 2.67 | 0.990 |
| 3 | 0.321 | 0.342 | 0.020 | 2.96 | 0.986 |
| 6 | 0.126 | 0.142 | 0.017 | 1.66 | 0.992 |
| 12 | 0.027 | 0.036 | 0.009 | 0.52 | 1.009 |

Rolling 5-year correlation ranges -0.099 to 0.924 (latest 0.704) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.30 (leads by 8 periods); Granger-causes at lag 1 (p=0.0072); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at monthly frequency · 428 overlapping observations (1991-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.951 | 0.952 | 0.001 | -1.82 | 0.995 |
| 3 | 0.796 | 0.800 | 0.004 | -2.50 | 0.993 |
| 6 | 0.666 | 0.675 | 0.009 | -2.14 | 0.989 |
| 12 | 0.473 | 0.484 | 0.012 | -1.35 | 0.992 |

Rolling 5-year correlation ranges -0.667 to 0.808 (latest -0.104) — unstable.


### Target for the overnight rate

peak |ρ| = 0.31 (lags by 8 periods); Granger-causes at lag 1 (p=0.0004); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: Valet V39079 · aligned at monthly frequency · 209 overlapping observations (2009-04-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.990 | 0.991 | 0.001 | 2.44 | 0.974 |
| 3 | 0.931 | 0.935 | 0.005 | 1.97 | 0.970 |
| 6 | 0.785 | 0.810 | 0.025 | 1.88 | 0.950 |
| 12 | 0.433 | 0.549 | 0.116 | 2.43 | 0.900 |

Rolling 5-year correlation ranges -0.768 to 0.701 (latest -0.723) — unstable.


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
