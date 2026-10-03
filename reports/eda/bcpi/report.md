# EDA — BCPI

*Generated 2026-10-03T10:22:30 · Bank of Canada Valet · M.BCPI*

> Monthly Bank of Canada commodity price index - Total

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Target for the overnight rate, Total CPI inflation, y/y %, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 4 clear passes (Total CPI inflation, y/y %; CPI-trim, y/y %; Monthly real GDP by industry, y/y %; Target for the overnight rate), 1 marginal pass (Unemployment rate (SA)).

*Why:* Passes for 5 of 5 target(s). Strongest evidence is for CPI-trim, y/y %: it leads it by 11 months with |ρ| = 0.44, above the 0.3 floor; it beats the AR benchmark out of sample at h=[1, 3, 6, 12] (best RMSE ratio 0.892, a 10.8% gain); it Granger-causes it (p = 0.0000 at lag 1). Also a clear pass for Total CPI inflation, y/y %; Monthly real GDP by industry, y/y %; Target for the overnight rate. Marginal for Unemployment rate (SA): the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate.

|  |  |
|---|---|
| Enter the model as | `yoy` — % change, year over year |
| Why | I(1) in levels; y/y is stationary and is the presentation convention |
| Series read as | index or price level (forced by --units index) |
| Order of integration | I(1) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | monthly |
| History | 36.7 years (1990-01-01 → 2026-09-01, n=441) |

**Strengths**

- leads Total CPI inflation, y/y % by 4 periods (|ρ|=0.55)
- beats the AR benchmark for Total CPI inflation, y/y % at h=[1, 3, 6, 12]
- leads CPI-trim, y/y % by 11 periods (|ρ|=0.44)
- beats the AR benchmark for CPI-trim, y/y % at h=[1, 3, 6, 12]
- leads Monthly real GDP by industry, y/y % by 1 periods (|ρ|=0.60)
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
| Total CPI inflation, y/y % | yes — ρ=0.55 at lead 4 | yes — best ratio 0.947 (h=[1, 3, 6, 12]) | yes — p=0.0000 at lag 1 | **PASS** |
| CPI-trim, y/y % | yes — ρ=0.44 at lead 11 | yes — best ratio 0.892 (h=[1, 3, 6, 12]) | yes — p=0.0000 at lag 1 | **PASS** |
| Monthly real GDP by industry, y/y % | yes — ρ=0.60 at lead 1 | yes — best ratio 0.979 (h=[1, 3, 6]) | yes — p=0.0000 at lag 1 | **PASS** |
| Unemployment rate (SA) | no — ρ=-0.26 at lead 11 | yes — best ratio 0.988 (h=[1, 3, 6, 12]) | yes — p=0.0005 at lag 1 | PASS (marginal) |
| Target for the overnight rate | no — ρ=-0.32 at lead -6 | yes — best ratio 0.903 (h=[1, 3, 6, 12]) | yes — p=0.0025 at lag 1 | **PASS** |

Passed 5 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** Chain Fisher index of the US-dollar prices of 26 commodities Canada produces, weighted by production: energy, metals, forestry, agriculture and fisheries. Monthly from 1972. The baseline model's commodity slot.

**Channel.** Canada's terms of trade in one number. Higher commodity prices raise export income, investment and the dollar, and feed consumer prices through energy and food. Ordered first in the structural model because world prices do not respond to Canadian shocks within the quarter.

**Typical lead.** Headline within a quarter through energy and food; core and activity over 2 to 6 quarters.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 1 month later (HAC t = 4.63, p = 0.000), which is the sign theory expects: energy and food prices in the index reach the CPI basket quickly.
- The correlation peaks with the variable 4 months ahead (ρ = 0.55), so it moves early enough to help a forecast.
- The 5-year rolling correlation moves between 0.221 and 0.872 (latest 0.456) without changing sign: the direction is stable, the strength is not.

**CPI-trim, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 1 month later (HAC t = 5.32, p = 0.000), which is the sign theory expects: commodity-driven income and input costs feed core inflation with a lag.
- The correlation peaks with the variable 11 months ahead (ρ = 0.44), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.581 and 0.827 (latest 0.217) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 3 months later (HAC t = 2.38, p = 0.017), which is the sign theory expects: a terms-of-trade gain raises income and resource investment.
- The correlation peaks with the variable 1 month ahead (ρ = 0.60), so it moves early enough to help a forecast.
- The 5-year rolling correlation moves between 0.037 and 0.872 (latest 0.726) without changing sign: the direction is stable, the strength is not.

**Unemployment rate (SA)** (expected -, observed -: matches)

- A rise in the variable is followed by a lower target 3 months later (HAC t = -3.12, p = 0.002), which is the sign theory expects: resource investment and income lower unemployment.
- The correlation peaks with the variable 11 months ahead (ρ = -0.26), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.715 and 0.776 (latest 0.076) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 12 months later (HAC t = 2.19, p = 0.029), which is the sign theory expects: a terms-of-trade gain adds to demand and inflation, inviting tightening.
- The correlation peaks with the target 6 months ahead (ρ = -0.32): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.879 and 0.777 (latest -0.851) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (% change, year over year), a shock fades by half in 8.7 months. Shocks are moderately persistent and play out within about a year.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 441 |
| Span | 1990-01-01 → 2026-09-01 |
| Frequency | monthly (median gap 31.0 days) |
| Missing periods | 0 |
| Gaps | 0 |
| Duplicate dates | 0 |
| Longest flat run | 0 |
| Last observation | 2026-09-01 (1.0 periods ago) |
| Publication lag | — |

## 2. Transform choice

Transforms defined for this series: `level`, `log`, `diff`, `log_diff`, `pct`, `saar`, `yoy`, `diff2`.

Analysis below uses **`yoy`** (% change, year over year).

## 3. Stationarity and order of integration

**I(1)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.2850 | no | 0.0100 | non-stationary (both tests agree) |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.000 |
| Trend strength | 0.904 |
| Seasonal dummy F-test p | 0.1002 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.923 |
| Shock half-life | 8.7 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0000 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 441 | 442.857 | 164.665 | 224.050 | 412.300 | 919.330 | 0.47 |
| pre-2020 | 360 | 404.240 | 146.258 | 224.050 | 367.415 | 881.310 | 0.71 |
| 2020-2021 | 24 | 493.413 | 130.431 | 238.700 | 467.900 | 694.630 | -0.09 |
| post-2022 | 57 | 665.468 | 88.317 | 573.790 | 628.910 | 919.330 | 1.44 |

### `yoy`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 429 | 4.856 | 22.144 | -48.838 | 2.859 | 141.609 | 0.81 |
| pre-2020 | 348 | 3.386 | 18.895 | -46.236 | 3.286 | 53.844 | -0.26 |
| 2020-2021 | 24 | 26.444 | 45.682 | -48.838 | 11.298 | 141.609 | 0.55 |
| post-2022 | 57 | 4.743 | 21.572 | -35.182 | 0.855 | 59.962 | 0.67 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

5 observations (1.17%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 2021-04-01 | 141.609 | 8.41 |
| 2021-05-01 | 86.668 | 5.08 |
| 2021-03-01 | 82.787 | 4.84 |
| 2021-06-01 | 70.703 | 4.11 |
| 2021-10-01 | 70.211 | 4.08 |

CUSUM test on recursive residuals: p = 0.8373 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 0.23 | 0.7945 | no |
| COVID-19 shock | 0.66 | 0.5192 | no |
| 2022 tightening cycle | 0.17 | 0.8470 | no |

**no break detected at the tested dates**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | 4 | 0.547 | 0.480 | 0.0000 | 0.9468 @ h=6 |
| CPI-trim, y/y % | 11 | 0.442 | 0.148 | 0.0000 | 0.8918 @ h=6 |
| Monthly real GDP by industry, y/y % | 1 | 0.598 | 0.582 | 0.0000 | 0.9785 @ h=3 |
| Unemployment rate (SA) | 11 | -0.263 | -0.169 | 0.0005 | 0.988 @ h=3 |
| Target for the overnight rate | -6 | -0.317 | -0.207 | 0.0025 | 0.9027 @ h=12 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.55 (leads by 4 periods); Granger-causes at lag 1 (p=0.0); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at monthly frequency · 380 overlapping observations (1995-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.887 | 0.895 | 0.008 | 4.63 | 0.971 |
| 3 | 0.654 | 0.686 | 0.032 | 4.46 | 0.961 |
| 6 | 0.379 | 0.452 | 0.073 | 3.49 | 0.947 |
| 12 | 0.047 | 0.135 | 0.088 | 1.48 | 0.962 |

Rolling 5-year correlation ranges 0.221 to 0.872 (latest 0.456) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.44 (leads by 11 periods); Granger-causes at lag 1 (p=0.0); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: Valet CPI_TRIM · aligned at monthly frequency · 380 overlapping observations (1995-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.971 | 0.974 | 0.003 | 5.32 | 0.958 |
| 3 | 0.897 | 0.916 | 0.019 | 4.60 | 0.900 |
| 6 | 0.724 | 0.780 | 0.056 | 3.54 | 0.892 |
| 12 | 0.384 | 0.507 | 0.123 | 2.41 | 0.902 |

Rolling 5-year correlation ranges -0.581 to 0.827 (latest 0.217) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.60 (leads by 1 periods); Granger-causes at lag 1 (p=0.0); beats the AR benchmark out-of-sample at h=[1, 3, 6]; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at monthly frequency · 343 overlapping observations (1998-01-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.774 | 0.785 | 0.011 | 2.10 | 0.986 |
| 3 | 0.321 | 0.359 | 0.038 | 2.38 | 0.979 |
| 6 | 0.126 | 0.146 | 0.021 | 1.60 | 0.997 |
| 12 | 0.027 | 0.040 | 0.013 | 0.64 | 1.017 |

Rolling 5-year correlation ranges 0.037 to 0.872 (latest 0.726) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.26 (leads by 11 periods); Granger-causes at lag 1 (p=0.0005); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at monthly frequency · 428 overlapping observations (1991-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.951 | 0.952 | 0.001 | -2.25 | 0.990 |
| 3 | 0.796 | 0.802 | 0.006 | -3.12 | 0.988 |
| 6 | 0.666 | 0.675 | 0.010 | -2.39 | 0.991 |
| 12 | 0.473 | 0.495 | 0.022 | -1.73 | 0.990 |

Rolling 5-year correlation ranges -0.715 to 0.776 (latest 0.076) — unstable.


### Target for the overnight rate

peak |ρ| = 0.32 (lags by 6 periods); Granger-causes at lag 1 (p=0.0025); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: Valet V39079 · aligned at monthly frequency · 210 overlapping observations (2009-04-01 → 2026-09-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.990 | 0.990 | 0.000 | 2.15 | 0.983 |
| 3 | 0.931 | 0.935 | 0.004 | 1.69 | 0.977 |
| 6 | 0.785 | 0.806 | 0.021 | 1.60 | 0.959 |
| 12 | 0.433 | 0.547 | 0.114 | 2.19 | 0.903 |

Rolling 5-year correlation ranges -0.879 to 0.777 (latest -0.851) — unstable.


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
