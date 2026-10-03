# EDA — GSCPI

*Generated 2026-10-03T10:16:50 · helpers.data.gscpi*

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Target for the overnight rate, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 4 marginal passes (CPI-trim, y/y %; Monthly real GDP by industry, y/y %; Unemployment rate (SA); Target for the overnight rate), 1 fail (Total CPI inflation, y/y %). Every pass is marginal, so this is the weakest kind of KEEP.

*Why:* Passes for 4 of 5 target(s). Marginal for CPI-trim, y/y %: the pass rests only on an RMSE gain under 2%, so it would not survive a stricter gate. Marginal for Monthly real GDP by industry, y/y %: the pass rests only on Granger, so it would not survive a stricter gate. Marginal for Unemployment rate (SA): the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate. Marginal for Target for the overnight rate: the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate. Fails all three tests for Total CPI inflation, y/y %. Every pass is marginal, so treat this KEEP as provisional.

|  |  |
|---|---|
| Enter the model as | `diff` — first difference |
| Why | already expressed as a rate and I(1) in levels; the first difference is the change in percentage points, which is how the Bank discusses it |
| Series read as | percent (forced by --units percent) |
| Order of integration | I(1) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | monthly |
| History | 28.6 years (1998-01-01 → 2026-08-01, n=344) |

**Strengths**

- beats the AR benchmark for CPI-trim, y/y % at h=[12]
- beats the AR benchmark for Unemployment rate (SA) at h=[1, 3]
- beats the AR benchmark for Target for the overnight rate at h=[1, 3, 6, 12]

**Red flags**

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
| Total CPI inflation, y/y % | no — ρ=-0.16 at lead -8 | no — best ratio 1.002 | no — p=0.1616 at lag 7 | fail |
| CPI-trim, y/y % | no — ρ=-0.11 at lead 1 | yes — best ratio 1.000 (h=[12]) | no — p=0.2006 at lag 12 | PASS (marginal) |
| Monthly real GDP by industry, y/y % | no — ρ=-0.20 at lead -9 | no — best ratio 1.002 | yes — p=0.0006 at lag 11 | PASS (marginal) |
| Unemployment rate (SA) | no — ρ=0.19 at lead 2 | yes — best ratio 0.987 (h=[1, 3]) | yes — p=0.0000 at lag 1 | PASS (marginal) |
| Target for the overnight rate | no — ρ=-0.16 at lead 9 | yes — best ratio 0.984 (h=[1, 3, 6, 12]) | yes — p=0.0003 at lag 1 | PASS (marginal) |

Passed 4 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** The New York Fed's composite of shipping costs and PMI delivery-time, backlog and inventory components, in standard deviations from its 1998-onward mean. Monthly.

**Channel.** Supply-chain strain raises the cost and delay of imported inputs and goods, pushing goods inflation up while restraining output: a supply shock with the opposite sign on prices and activity.

**Typical lead.** Goods prices respond within 2 to 4 quarters; the 2021-22 episode peaked about a year before core inflation did.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected +, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.373 at h=6), so the data say nothing reliable about direction. Theory expects a positive sign: import and input-cost pressure passes into goods prices.
- The correlation peaks with the target 8 months ahead (ρ = -0.16): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.349 and 0.208 (latest -0.283) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected +, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.256 at h=12), so the data say nothing reliable about direction. Theory expects a positive sign: the pressure reaches core goods prices with a lag, as the 2021-22 episode showed.
- The correlation peaks with the variable 1 month ahead (ρ = -0.11), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.421 and 0.159 (latest -0.311) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected -, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.079 at h=12), so the data say nothing reliable about direction. Theory expects a negative sign: bottlenecks ration inputs and delay deliveries, holding back production.
- The correlation peaks with the target 9 months ahead (ρ = -0.20): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.392 and 0.189 (latest -0.204) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected +, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.150 at h=1), so the data say nothing reliable about direction. Theory expects a positive sign: a supply shock that restrains output restrains hiring.
- The correlation peaks with the variable 2 months ahead (ρ = 0.19), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.144 and 0.403 (latest 0.313) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed -: contradicts)

- A rise in the variable is followed by a lower target 6 months later (HAC t = -2.01, p = 0.044). **Counter-intuitive:** theory expects a positive sign (the Bank tightens when imported cost pressure threatens to feed expectations, even if it looks through the first round). Check for a common driver or the policy reaction function before relying on it. Expect a Q&A question on this.
- The correlation peaks with the variable 9 months ahead (ρ = -0.16), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.245 and 0.143 (latest 0.011) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (first difference), a shock fades by half in 0.3 months. That is fast: period-to-period moves are mostly noise, and the information is in the cumulated change, not the latest print.
- Its dynamics shift at COVID-19 shock (Chow test, 5%). Evidence from before the break may not describe today's economy, so lean on the post-break sample when defending the relationship.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 344 |
| Span | 1998-01-01 → 2026-08-01 |
| Frequency | monthly (median gap 31.0 days) |
| Missing periods | 0 |
| Gaps | 0 |
| Duplicate dates | 0 |
| Longest flat run | 0 |
| Last observation | 2026-08-01 (2.0 periods ago) |
| Publication lag | — |

## 2. Transform choice

Transforms defined for this series: `level`, `diff`, `pct`, `yoy`, `diff2`.

Analysis below uses **`diff`** (first difference).

## 3. Stationarity and order of integration

**I(1)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.0022 | yes | 0.0100 | conflicting (ADF says stationary, KPSS disagrees) — likely trend-stationary or near-unit-root |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.023 |
| Trend strength | 0.714 |
| Seasonal dummy F-test p | 0.3668 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.077 |
| Shock half-life | 0.3 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0627 |
| Serially correlated | no |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 344 | 0.008 | 1.003 | -1.591 | -0.228 | 4.431 | 1.96 |
| pre-2020 | 264 | -0.292 | 0.496 | -1.530 | -0.360 | 1.578 | 0.37 |
| 2020-2021 | 24 | 2.341 | 1.232 | 0.057 | 2.583 | 4.431 | -0.25 |
| post-2022 | 56 | 0.423 | 1.215 | -1.591 | 0.001 | 3.707 | 0.89 |

### `diff`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 343 | 0.006 | 0.384 | -1.480 | 0.036 | 1.388 | -0.15 |
| pre-2020 | 263 | 0.004 | 0.329 | -1.056 | 0.033 | 0.876 | -0.16 |
| 2020-2021 | 24 | 0.184 | 0.668 | -1.480 | 0.296 | 1.388 | -0.54 |
| post-2022 | 56 | -0.060 | 0.443 | -1.325 | -0.040 | 1.172 | -0.20 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

1 observations (0.29%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 2020-08-01 | -1.480 | -4.44 |

CUSUM test on recursive residuals: p = 0.9795 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 2.29 | 0.1033 | no |
| COVID-19 shock | 4.98 | 0.0074 | yes |
| 2022 tightening cycle | 0.80 | 0.4499 | no |

**structural break indicated at: COVID-19 shock**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | -8 | -0.162 | -0.089 | 0.1616 | 1.0021 @ h=12 |
| CPI-trim, y/y % | 1 | -0.115 | -0.109 | 0.2006 | 0.9997 @ h=12 |
| Monthly real GDP by industry, y/y % | -9 | -0.204 | -0.000 | 0.0006 | 1.0022 @ h=12 |
| Unemployment rate (SA) | 2 | 0.192 | 0.064 | 0.0000 | 0.9865 @ h=1 |
| Target for the overnight rate | 9 | -0.158 | -0.046 | 0.0003 | 0.984 @ h=6 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.16 (lags by 8 periods); no Granger causality (best p=0.1616); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at monthly frequency · 343 overlapping observations (1998-02-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.890 | 0.890 | 0.000 | -0.34 | 1.006 |
| 3 | 0.661 | 0.661 | 0.000 | 0.13 | 1.006 |
| 6 | 0.382 | 0.384 | 0.002 | -0.89 | 1.003 |
| 12 | 0.043 | 0.047 | 0.004 | 0.87 | 1.002 |

Rolling 5-year correlation ranges -0.349 to 0.208 (latest -0.283) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.11 (leads by 1 periods); no Granger causality (best p=0.2006); beats the AR benchmark out-of-sample at h=[12]; relationship unstable over time

Source: Valet CPI_TRIM · aligned at monthly frequency · 343 overlapping observations (1998-02-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.971 | 0.971 | 0.000 | -0.62 | 1.003 |
| 3 | 0.897 | 0.897 | 0.000 | -0.00 | 1.004 |
| 6 | 0.718 | 0.718 | 0.000 | 0.18 | 1.004 |
| 12 | 0.361 | 0.367 | 0.005 | 1.14 | 1.000 |

Rolling 5-year correlation ranges -0.421 to 0.159 (latest -0.311) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.20 (lags by 9 periods); Granger-causes at lag 11 (p=0.0006); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at monthly frequency · 342 overlapping observations (1998-02-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.774 | 0.777 | 0.004 | -0.91 | 1.003 |
| 3 | 0.320 | 0.322 | 0.002 | -0.55 | 1.005 |
| 6 | 0.126 | 0.126 | 0.000 | -0.15 | 1.004 |
| 12 | 0.028 | 0.033 | 0.005 | 1.75 | 1.002 |

Rolling 5-year correlation ranges -0.392 to 0.189 (latest -0.204) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.19 (leads by 2 periods); Granger-causes at lag 1 (p=0.0); beats the AR benchmark out-of-sample at h=[1, 3]; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at monthly frequency · 343 overlapping observations (1998-02-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.877 | 0.885 | 0.008 | 1.44 | 0.987 |
| 3 | 0.507 | 0.521 | 0.014 | 1.17 | 0.996 |
| 6 | 0.266 | 0.269 | 0.003 | 1.02 | 1.001 |
| 12 | 0.045 | 0.045 | 0.000 | -0.31 | 1.004 |

Rolling 5-year correlation ranges -0.144 to 0.403 (latest 0.313) — unstable.


### Target for the overnight rate

peak |ρ| = 0.16 (leads by 9 periods); Granger-causes at lag 1 (p=0.0003); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: Valet V39079 · aligned at monthly frequency · 209 overlapping observations (2009-04-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.990 | 0.991 | 0.001 | -1.81 | 0.987 |
| 3 | 0.931 | 0.934 | 0.003 | -1.97 | 0.987 |
| 6 | 0.785 | 0.794 | 0.009 | -2.01 | 0.984 |
| 12 | 0.433 | 0.445 | 0.012 | -1.50 | 0.994 |

Rolling 5-year correlation ranges -0.245 to 0.143 (latest 0.011) — unstable.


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
