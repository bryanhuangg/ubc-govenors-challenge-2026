# EDA — EMP_MANUF

*Generated 2026-10-03T10:26:20 · Statistics Canada · v2057609 (table 14100355)*

> Canada;Manufacturing;Estimate;Seasonally adjusted

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Target for the overnight rate, Total CPI inflation, y/y %, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 3 clear passes (Total CPI inflation, y/y %; Monthly real GDP by industry, y/y %; Target for the overnight rate), 2 marginal passes (CPI-trim, y/y %; Unemployment rate (SA)).

*Why:* Passes for 5 of 5 target(s). Strongest evidence is for Target for the overnight rate: it leads it by 12 months with |ρ| = 0.34, above the 0.3 floor; it beats the AR benchmark out of sample at h=[1, 3, 6, 12] (best RMSE ratio 0.963, a 3.7% gain); it Granger-causes it (p = 0.0160 at lag 1). Also a clear pass for Total CPI inflation, y/y %; Monthly real GDP by industry, y/y %. Marginal for CPI-trim, y/y %: the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate. Marginal for Unemployment rate (SA): the pass rests only on Granger, so it would not survive a stricter gate.

|  |  |
|---|---|
| Enter the model as | `yoy` — % change, year over year |
| Why | I(1) in levels; y/y is stationary and is the presentation convention |
| Series read as | index or price level (forced by --units level) |
| Order of integration | I(1) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | monthly |
| History | 36.6 years (1990-01-01 → 2026-08-01, n=440) |

**Strengths**

- leads Total CPI inflation, y/y % by 3 periods (|ρ|=0.32)
- beats the AR benchmark for Total CPI inflation, y/y % at h=[1, 3, 6]
- beats the AR benchmark for CPI-trim, y/y % at h=[1, 3, 6]
- beats the AR benchmark for Monthly real GDP by industry, y/y % at h=[6, 12]
- leads Target for the overnight rate by 12 periods (|ρ|=0.34)
- beats the AR benchmark for Target for the overnight rate at h=[1, 3, 6, 12]

**Red flags**

- structural break at 2008-09 financial crisis, COVID-19 shock — expect a Q&A question on this

### How this verdict was reached

A variable passes for a target when ANY of the three tests below holds. Passing at least one target gives KEEP, passing none gives WEAK, and a correlation above 0.9 with something already on the shortlist downgrades KEEP to KEEP ONE.

| Test | Passes when | Threshold set in |
|---|---|---|
| Leads the target | peak \|correlation\| >= 0.3 at a positive lead | config.LEAD_CORR |
| Beats the AR benchmark | out-of-sample RMSE ratio < 1.0 at one or more horizons | relationships.oos_gain (fixed at 1.0) |
| Granger causality | lowest p-value across the tested lags < 0.05 | relationships.granger (fixed at 0.05) |

| Target | Leads | Beats AR benchmark | Granger | Result |
|---|---|---|---|---|
| Total CPI inflation, y/y % | yes — ρ=0.32 at lead 3 | yes — best ratio 0.991 (h=[1, 3, 6]) | yes — p=0.0171 at lag 1 | **PASS** |
| CPI-trim, y/y % | no — ρ=0.11 at lead 8 | yes — best ratio 0.988 (h=[1, 3, 6]) | yes — p=0.0023 at lag 4 | PASS (marginal) |
| Monthly real GDP by industry, y/y % | no — ρ=0.68 at lead 0 | yes — best ratio 0.977 (h=[6, 12]) | yes — p=0.0000 at lag 2 | **PASS** |
| Unemployment rate (SA) | no — ρ=0.38 at lead -12 | no — best ratio 1.002 | yes — p=0.0064 at lag 12 | PASS (marginal) |
| Target for the overnight rate | yes — ρ=0.34 at lead 12 | yes — best ratio 0.963 (h=[1, 3, 6, 12]) | yes — p=0.0160 at lag 1 | **PASS** |

Passed 5 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** Employment in manufacturing, thousands, seasonally adjusted, monthly from 1976. Enters as year-over-year growth.

**Channel.** Manufacturing is the sector most exposed to US demand, the exchange rate and tariffs. Falling manufacturing employment while services hold up points to a sectoral shock and mismatch rather than economy-wide slack, which matters for how much disinflation to expect.

**Typical lead.** Follows export orders by 1 to 2 quarters.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 1 month later (HAC t = 2.26, p = 0.024), which is the sign theory expects: manufacturing hiring signals strong goods demand and exports.
- The correlation peaks with the variable 3 months ahead (ρ = 0.32), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.561 and 0.696 (latest 0.597) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 1 month later (HAC t = 2.85, p = 0.004), which is the sign theory expects: goods-sector tightness feeds wages and core.
- The correlation peaks with the variable 8 months ahead (ρ = 0.11), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.79 and 0.628 (latest 0.624) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 12 months later (HAC t = 2.27, p = 0.024), which is the sign theory expects: manufacturing output and employment move with the goods cycle.
- The correlation peaks in the same period (ρ = 0.68): the variable moves with the target, which helps nowcast it more than forecast it.
- The 5-year rolling correlation swings between -0.444 and 0.902 (latest 0.516) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected -, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.143 at h=12), so the data say nothing reliable about direction. Theory expects a negative sign: factory hiring lowers unemployment, concentrated in Ontario and Quebec.
- The correlation peaks with the target 12 months ahead (ρ = 0.38): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.812 and 0.683 (latest -0.73) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 1 month later (HAC t = 2.32, p = 0.020), which is the sign theory expects: a goods-sector upswing adds to demand pressure.
- The correlation peaks with the variable 12 months ahead (ρ = 0.34), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.312 and 0.728 (latest 0.104) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (% change, year over year), a shock fades by half in 6.7 months. Shocks are moderately persistent and play out within about a year.
- Its dynamics shift at 2008-09 financial crisis, COVID-19 shock (Chow test, 5%). Evidence from before the break may not describe today's economy, so lean on the post-break sample when defending the relationship.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 440 |
| Span | 1990-01-01 → 2026-08-01 |
| Frequency | monthly (median gap 31.0 days) |
| Missing periods | 0 |
| Gaps | 0 |
| Duplicate dates | 0 |
| Longest flat run | 1 |
| Last observation | 2026-08-01 (2.0 periods ago) |
| Publication lag | 34 days |

## 2. Transform choice

Transforms defined for this series: `level`, `log`, `diff`, `log_diff`, `pct`, `saar`, `yoy`, `diff2`.

Analysis below uses **`yoy`** (% change, year over year).

## 3. Stationarity and order of integration

**I(1)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.6509 | no | 0.0100 | non-stationary (both tests agree) |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.000 |
| Trend strength | 0.981 |
| Seasonal dummy F-test p | 0.5325 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.902 |
| Shock half-life | 6.7 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0000 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 440 | 1,917.134 | 192.977 | 1,452.300 | 1,845.350 | 2,334.900 | 0.74 |
| pre-2020 | 360 | 1,943.471 | 201.481 | 1,710.200 | 1,894.000 | 2,334.900 | 0.52 |
| 2020-2021 | 24 | 1,718.692 | 81.234 | 1,452.300 | 1,746.000 | 1,793.900 | -2.08 |
| post-2022 | 56 | 1,832.871 | 23.663 | 1,779.400 | 1,833.700 | 1,874.600 | -0.36 |

### `yoy`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 428 | -0.236 | 3.918 | -17.805 | 0.040 | 21.194 | -0.17 |
| pre-2020 | 348 | -0.458 | 3.749 | -10.464 | -0.128 | 6.903 | -0.32 |
| 2020-2021 | 24 | 0.294 | 7.824 | -17.805 | 0.777 | 21.194 | 0.18 |
| post-2022 | 56 | 0.913 | 1.772 | -2.775 | 1.195 | 4.741 | -0.14 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

3 observations (0.70%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 2021-04-01 | 21.194 | 6.22 |
| 2020-04-01 | -17.805 | -5.25 |
| 2020-05-01 | -13.665 | -4.03 |

CUSUM test on recursive residuals: p = 0.5567 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 5.72 | 0.0035 | yes |
| COVID-19 shock | 12.60 | 0.0000 | yes |
| 2022 tightening cycle | 0.81 | 0.4472 | no |

**structural break indicated at: 2008-09 financial crisis, COVID-19 shock**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | 3 | 0.322 | 0.284 | 0.0171 | 0.9914 @ h=3 |
| CPI-trim, y/y % | 8 | 0.110 | 0.038 | 0.0023 | 0.9882 @ h=3 |
| Monthly real GDP by industry, y/y % | 0 | 0.684 | 0.684 | 0.0000 | 0.9774 @ h=12 |
| Unemployment rate (SA) | -12 | 0.379 | -0.176 | 0.0064 | 1.0022 @ h=6 |
| Target for the overnight rate | 12 | 0.336 | 0.183 | 0.0160 | 0.9628 @ h=12 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.32 (leads by 3 periods); Granger-causes at lag 1 (p=0.0171); beats the AR benchmark out-of-sample at h=[1, 3, 6]; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at monthly frequency · 380 overlapping observations (1995-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.887 | 0.888 | 0.002 | 2.26 | 0.999 |
| 3 | 0.654 | 0.663 | 0.009 | 2.17 | 0.991 |
| 6 | 0.379 | 0.394 | 0.015 | 1.61 | 0.993 |
| 12 | 0.047 | 0.060 | 0.014 | 0.83 | 1.002 |

Rolling 5-year correlation ranges -0.561 to 0.696 (latest 0.597) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.11 (leads by 8 periods); Granger-causes at lag 4 (p=0.0023); beats the AR benchmark out-of-sample at h=[1, 3, 6]; relationship unstable over time

Source: Valet CPI_TRIM · aligned at monthly frequency · 380 overlapping observations (1995-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.971 | 0.972 | 0.001 | 2.85 | 0.994 |
| 3 | 0.897 | 0.901 | 0.004 | 2.29 | 0.988 |
| 6 | 0.724 | 0.730 | 0.006 | 1.31 | 0.995 |
| 12 | 0.384 | 0.389 | 0.005 | 0.49 | 1.007 |

Rolling 5-year correlation ranges -0.79 to 0.628 (latest 0.624) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.68 (moves contemporaneously with periods); Granger-causes at lag 2 (p=0.0); beats the AR benchmark out-of-sample at h=[6, 12]; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at monthly frequency · 343 overlapping observations (1998-01-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.774 | 0.775 | 0.001 | -0.84 | 1.004 |
| 3 | 0.321 | 0.327 | 0.005 | 0.93 | 1.000 |
| 6 | 0.126 | 0.159 | 0.034 | 1.54 | 0.986 |
| 12 | 0.027 | 0.087 | 0.060 | 2.27 | 0.977 |

Rolling 5-year correlation ranges -0.444 to 0.902 (latest 0.516) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.38 (lags by 12 periods); Granger-causes at lag 12 (p=0.0064); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at monthly frequency · 428 overlapping observations (1991-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.951 | 0.951 | 0.000 | -0.79 | 1.002 |
| 3 | 0.796 | 0.797 | 0.000 | -0.57 | 1.004 |
| 6 | 0.666 | 0.671 | 0.005 | -1.15 | 1.002 |
| 12 | 0.473 | 0.490 | 0.018 | -1.47 | 1.005 |

Rolling 5-year correlation ranges -0.812 to 0.683 (latest -0.73) — unstable.


### Target for the overnight rate

peak |ρ| = 0.34 (leads by 12 periods); Granger-causes at lag 1 (p=0.016); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: Valet V39079 · aligned at monthly frequency · 209 overlapping observations (2009-04-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.990 | 0.990 | 0.000 | 2.32 | 0.989 |
| 3 | 0.931 | 0.934 | 0.003 | 1.94 | 0.985 |
| 6 | 0.785 | 0.797 | 0.012 | 1.72 | 0.979 |
| 12 | 0.433 | 0.478 | 0.046 | 2.10 | 0.963 |

Rolling 5-year correlation ranges -0.312 to 0.728 (latest 0.104) — unstable.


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
