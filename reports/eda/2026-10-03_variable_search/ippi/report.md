# EDA — IPPI

*Generated 2026-10-03T10:19:54 · Statistics Canada · v1230995983 (table 18100265)*

> Canada;Total, Industrial product price index (IPPI)

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Total CPI inflation, y/y %**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 3 marginal passes (Total CPI inflation, y/y %; CPI-trim, y/y %; Monthly real GDP by industry, y/y %), 2 fails (Unemployment rate (SA); Target for the overnight rate). Every pass is marginal, so this is the weakest kind of KEEP.

*Why:* Passes for 3 of 5 target(s). Marginal for Total CPI inflation, y/y %: the pass rests only on Granger, so it would not survive a stricter gate. Marginal for CPI-trim, y/y %: the pass rests only on Granger, so it would not survive a stricter gate. Marginal for Monthly real GDP by industry, y/y %: the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate. Fails all three tests for Unemployment rate (SA); Target for the overnight rate. Every pass is marginal, so treat this KEEP as provisional.

|  |  |
|---|---|
| Enter the model as | `diff2` — second difference |
| Why | level and first difference both look non-stationary |
| Series read as | index or price level (forced by --units index) |
| Order of integration | I(2) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | monthly |
| History | 36.6 years (1990-01-01 → 2026-08-01, n=440) |

**Strengths**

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
| Total CPI inflation, y/y % | no — ρ=-0.12 at lead -1 | no — best ratio 1.001 | yes — p=0.0000 at lag 11 | PASS (marginal) |
| CPI-trim, y/y % | no — ρ=-0.03 at lead -1 | no — best ratio 1.005 | yes — p=0.0019 at lag 12 | PASS (marginal) |
| Monthly real GDP by industry, y/y % | no — ρ=0.11 at lead 11 | yes — best ratio 1.000 (h=[3]) | yes — p=0.0114 at lag 11 | PASS (marginal) |
| Unemployment rate (SA) | no — ρ=0.04 at lead -1 | no — best ratio 1.002 | no — p=0.3413 at lag 2 | fail |
| Target for the overnight rate | no — ρ=0.03 at lead -12 | no — best ratio 1.010 | no — p=0.1018 at lag 10 | fail |

Passed 3 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** Prices received by Canadian manufacturers for major product groups, excluding sales taxes and transport beyond the factory gate. Monthly from 1956; enters as year-over-year growth.

**Channel.** Producer prices are the input-cost stage of the pricing chain: cost pressure at the factory gate passes to consumer goods prices with a lag. The index is also heavily weighted to energy and metals, so it carries commodity shocks.

**Typical lead.** Goods prices respond over 1 to 3 quarters; the core response is smaller and slower.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 12 months later (HAC t = 2.36, p = 0.018), which is the sign theory expects: factory-gate price increases pass to consumer goods prices.
- The correlation peaks with the target 1 month ahead (ρ = -0.12): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.271 and 0.05 (latest -0.076) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected +, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.228 at h=12), so the data say nothing reliable about direction. Theory expects a positive sign: cost pass-through reaches core goods with a lag.
- The correlation peaks with the target 1 month ahead (ρ = -0.03): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.253 and 0.143 (latest -0.062) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected ?, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.116 at h=3), so the data say nothing reliable about direction.
- The correlation peaks with the variable 11 months ahead (ρ = 0.11), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.172 and 0.139 (latest -0.082) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected ?, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.086 at h=12), so the data say nothing reliable about direction.
- The correlation peaks with the target 1 month ahead (ρ = 0.04): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.139 and 0.196 (latest 0.072) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.554 at h=3), so the data say nothing reliable about direction. Theory expects a positive sign: cost pressure that threatens to pass into consumer prices invites tightening.
- The correlation peaks with the target 12 months ahead (ρ = 0.03): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.165 and 0.09 (latest -0.01) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (second difference), a shock fades by half in 0.5 months. That is fast: period-to-period moves are mostly noise, and the information is in the cumulated change, not the latest print.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 440 |
| Span | 1990-01-01 → 2026-08-01 |
| Frequency | monthly (median gap 31.0 days) |
| Missing periods | 0 |
| Gaps | 0 |
| Duplicate dates | 0 |
| Longest flat run | 3 |
| Last observation | 2026-08-01 (2.0 periods ago) |
| Publication lag | 47 days |

## 2. Transform choice

Transforms defined for this series: `level`, `log`, `diff`, `log_diff`, `pct`, `saar`, `yoy`, `diff2`.

Analysis below uses **`diff2`** (second difference).

## 3. Stationarity and order of integration

**I(2)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.9986 | no | 0.0100 | non-stationary (both tests agree) |
| `diff` | 0.0000 | yes | 0.0367 | conflicting (ADF says stationary, KPSS disagrees) — likely trend-stationary or near-unit-root |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.000 |
| Trend strength | 0.992 |
| Seasonal dummy F-test p | 0.0001 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | -0.275 |
| Shock half-life | 0.5 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0000 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 440 | 88.037 | 20.499 | 58.800 | 83.650 | 148.200 | 0.88 |
| pre-2020 | 360 | 80.245 | 11.934 | 58.800 | 79.900 | 101.600 | -0.07 |
| 2020-2021 | 24 | 106.521 | 7.758 | 97.000 | 103.200 | 118.200 | 0.30 |
| post-2022 | 56 | 130.209 | 6.474 | 121.300 | 128.100 | 148.200 | 1.52 |

### `diff2`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 438 | 0.003 | 0.950 | -3.900 | 0.000 | 5.300 | 0.09 |
| pre-2020 | 358 | -0.001 | 0.697 | -2.500 | 0.000 | 2.200 | -0.05 |
| 2020-2021 | 24 | 0.017 | 1.254 | -3.100 | -0.150 | 2.800 | -0.04 |
| post-2022 | 56 | 0.023 | 1.833 | -3.900 | -0.100 | 5.300 | 0.09 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

8 observations (1.83%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 2026-01-01 | 5.300 | 7.15 |
| 2022-11-01 | -3.900 | -5.26 |
| 2026-06-01 | -3.800 | -5.13 |
| 2022-06-01 | -3.300 | -4.45 |
| 2026-02-01 | -3.300 | -4.45 |
| 2026-03-01 | 3.200 | 4.32 |
| 2022-10-01 | 3.100 | 4.18 |
| 2021-06-01 | -3.100 | -4.18 |

CUSUM test on recursive residuals: p = 1.0000 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 0.12 | 0.8825 | no |
| COVID-19 shock | 0.09 | 0.9119 | no |
| 2022 tightening cycle | 0.51 | 0.6039 | no |

**no break detected at the tested dates**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | -1 | -0.118 | -0.067 | 0.0000 | 1.0007 @ h=1 |
| CPI-trim, y/y % | -1 | -0.034 | -0.027 | 0.0019 | 1.0047 @ h=12 |
| Monthly real GDP by industry, y/y % | 11 | 0.106 | -0.057 | 0.0114 | 0.9998 @ h=3 |
| Unemployment rate (SA) | -1 | 0.035 | 0.029 | 0.3413 | 1.0022 @ h=3 |
| Target for the overnight rate | -12 | 0.030 | 0.006 | 0.1018 | 1.01 @ h=1 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.12 (lags by 1 periods); Granger-causes at lag 11 (p=0.0); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at monthly frequency · 380 overlapping observations (1995-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.887 | 0.888 | 0.001 | 1.80 | 1.001 |
| 3 | 0.654 | 0.655 | 0.001 | 1.16 | 1.003 |
| 6 | 0.379 | 0.380 | 0.001 | 1.02 | 1.005 |
| 12 | 0.047 | 0.052 | 0.005 | 2.36 | 1.003 |

Rolling 5-year correlation ranges -0.271 to 0.05 (latest -0.076) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.03 (lags by 1 periods); Granger-causes at lag 12 (p=0.0019); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet CPI_TRIM · aligned at monthly frequency · 380 overlapping observations (1995-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.971 | 0.971 | 0.000 | 0.06 | 1.008 |
| 3 | 0.897 | 0.897 | 0.000 | 0.22 | 1.006 |
| 6 | 0.724 | 0.724 | 0.000 | 0.56 | 1.006 |
| 12 | 0.384 | 0.385 | 0.001 | 1.21 | 1.005 |

Rolling 5-year correlation ranges -0.253 to 0.143 (latest -0.062) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.11 (leads by 11 periods); Granger-causes at lag 11 (p=0.0114); beats the AR benchmark out-of-sample at h=[3]; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at monthly frequency · 343 overlapping observations (1998-01-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.774 | 0.774 | 0.000 | 0.64 | 1.004 |
| 3 | 0.321 | 0.325 | 0.003 | 1.57 | 1.000 |
| 6 | 0.126 | 0.126 | 0.001 | 0.97 | 1.002 |
| 12 | 0.027 | 0.029 | 0.002 | 1.48 | 1.003 |

Rolling 5-year correlation ranges -0.172 to 0.139 (latest -0.082) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.04 (lags by 1 periods); no Granger causality (best p=0.3413); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at monthly frequency · 438 overlapping observations (1990-03-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.951 | 0.951 | 0.000 | -0.73 | 1.004 |
| 3 | 0.793 | 0.794 | 0.001 | -1.28 | 1.002 |
| 6 | 0.655 | 0.655 | 0.001 | -1.23 | 1.004 |
| 12 | 0.455 | 0.457 | 0.002 | -1.72 | 1.004 |

Rolling 5-year correlation ranges -0.139 to 0.196 (latest 0.072) — unstable.


### Target for the overnight rate

peak |ρ| = 0.03 (lags by 12 periods); no Granger causality (best p=0.1018); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet V39079 · aligned at monthly frequency · 209 overlapping observations (2009-04-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.990 | 0.990 | 0.000 | -0.44 | 1.010 |
| 3 | 0.931 | 0.931 | 0.000 | -0.59 | 1.011 |
| 6 | 0.785 | 0.785 | 0.000 | -0.52 | 1.012 |
| 12 | 0.433 | 0.433 | 0.000 | -0.32 | 1.014 |

Rolling 5-year correlation ranges -0.165 to 0.09 (latest -0.01) — unstable.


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
