# EDA — USDCAD

*Generated 2026-10-03T10:21:25 · StatCan v37426 + Valet FXMUSDCAD from 2017*

> USD/CAD, monthly average

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Target for the overnight rate, Total CPI inflation, y/y %, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 3 clear passes (Total CPI inflation, y/y %; CPI-trim, y/y %; Monthly real GDP by industry, y/y %), 2 marginal passes (Unemployment rate (SA); Target for the overnight rate).

*Why:* Passes for 5 of 5 target(s). Strongest evidence is for Monthly real GDP by industry, y/y %: it leads it by 5 months with |ρ| = 0.32, above the 0.3 floor; it beats the AR benchmark out of sample at h=[1, 3, 6, 12] (best RMSE ratio 0.970, a 3.0% gain); it Granger-causes it (p = 0.0042 at lag 1). Also a clear pass for Total CPI inflation, y/y %; CPI-trim, y/y %. Marginal for Unemployment rate (SA): the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate. Marginal for Target for the overnight rate: the pass rests only on an RMSE gain under 2%, so it would not survive a stricter gate.

|  |  |
|---|---|
| Enter the model as | `yoy` — % change, year over year |
| Why | I(1) in levels; y/y is stationary and is the presentation convention |
| Series read as | index or price level (forced by --units price) |
| Order of integration | I(1) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | monthly |
| History | 36.7 years (1990-01-01 → 2026-09-01, n=441) |

**Strengths**

- beats the AR benchmark for Total CPI inflation, y/y % at h=[1, 3, 6, 12]
- beats the AR benchmark for CPI-trim, y/y % at h=[3, 6, 12]
- leads Monthly real GDP by industry, y/y % by 5 periods (|ρ|=0.32)
- beats the AR benchmark for Monthly real GDP by industry, y/y % at h=[1, 3, 6, 12]
- beats the AR benchmark for Unemployment rate (SA) at h=[1, 3, 6]
- beats the AR benchmark for Target for the overnight rate at h=[12]

### How this verdict was reached

A variable passes for a target when ANY of the three tests below holds. Passing at least one target gives KEEP, passing none gives WEAK, and a correlation above 0.9 with something already on the shortlist downgrades KEEP to KEEP ONE.

| Test | Passes when | Threshold set in |
|---|---|---|
| Leads the target | peak \|correlation\| >= 0.3 at a positive lead | config.LEAD_CORR |
| Beats the AR benchmark | out-of-sample RMSE ratio < 1.0 at one or more horizons | relationships.oos_gain (fixed at 1.0) |
| Granger causality | lowest p-value across the tested lags < 0.05 | relationships.granger (fixed at 0.05) |

| Target | Leads | Beats AR benchmark | Granger | Result |
|---|---|---|---|---|
| Total CPI inflation, y/y % | no — ρ=-0.26 at lead 7 | yes — best ratio 0.977 (h=[1, 3, 6, 12]) | yes — p=0.0175 at lag 1 | **PASS** |
| CPI-trim, y/y % | no — ρ=-0.18 at lead 12 | yes — best ratio 0.954 (h=[3, 6, 12]) | yes — p=0.0396 at lag 2 | **PASS** |
| Monthly real GDP by industry, y/y % | yes — ρ=-0.32 at lead 5 | yes — best ratio 0.970 (h=[1, 3, 6, 12]) | yes — p=0.0042 at lag 1 | **PASS** |
| Unemployment rate (SA) | no — ρ=0.20 at lead 7 | yes — best ratio 0.992 (h=[1, 3, 6]) | yes — p=0.0262 at lag 1 | PASS (marginal) |
| Target for the overnight rate | no — ρ=0.16 at lead -4 | yes — best ratio 0.995 (h=[12]) | no — p=0.1147 at lag 11 | PASS (marginal) |

Passed 5 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** Canadian dollars per US dollar, daily. A rise is a weaker Canadian dollar.

**Channel.** Depreciation raises import prices (exchange-rate pass-through) and makes exports more competitive. The CAD also moves with oil prices, so the exchange rate carries commodity and terms-of-trade shocks into the Canadian economy.

**Typical lead.** Pass-through to consumer prices is small and spread over 1 to 2 years; trade volumes respond over several quarters.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected +, observed -: contradicts)

- A rise in the variable is followed by a lower target 6 months later (HAC t = -2.62, p = 0.009). **Counter-intuitive:** theory expects a positive sign (a weaker dollar makes imported goods more expensive (pass-through)). The usual explanation: the CAD tends to weaken when oil prices fall, and cheaper gasoline lowers headline CPI directly, which can swamp pass-through. Expect a Q&A question on this.
- The correlation peaks with the variable 7 months ahead (ρ = -0.26), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.782 and 0.326 (latest 0.326) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected +, observed -: contradicts)

- A rise in the variable is followed by a lower target 12 months later (HAC t = -2.30, p = 0.021). **Counter-intuitive:** theory expects a positive sign (pass-through reaches core goods prices, more slowly and less than headline). The usual explanation: a weaker CAD often signals a negative terms-of-trade shock that weakens demand and, with it, core inflation. Expect a Q&A question on this.
- The correlation peaks with the variable 12 months ahead (ρ = -0.18), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.596 and 0.688 (latest 0.447) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected ?, observed -: ambiguous)

- A rise in the variable is followed by a lower target 3 months later (HAC t = -3.10, p = 0.002). Theory is ambiguous here: depreciation boosts net exports (positive), but it usually reflects falling commodity prices that hurt Canadian income and investment (negative). The data side with the negative channel over this sample.
- The correlation peaks with the variable 5 months ahead (ρ = -0.32), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.759 and 0.345 (latest 0.065) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected ?, observed +: ambiguous)

- A rise in the variable is followed by a higher target 1 month later (HAC t = 3.37, p = 0.001). Theory is ambiguous here: competitiveness gains lower unemployment, while the terms-of-trade loss behind the depreciation raises it. The data side with the positive channel over this sample.
- The correlation peaks with the variable 7 months ahead (ρ = 0.20), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.829 and 0.792 (latest -0.502) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected ?, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.117 at h=12), so the data say nothing reliable about direction.
- The correlation peaks with the target 4 months ahead (ρ = 0.16): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.791 and 0.768 (latest 0.336) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (% change, year over year), a shock fades by half in 11.5 months. Shocks are moderately persistent and play out within about a year.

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
| `level` | 0.4152 | no | 0.0541 | conflicting (ADF says unit root, KPSS says stationary) — treat as borderline |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.008 |
| Trend strength | 0.954 |
| Seasonal dummy F-test p | 0.1615 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.941 |
| Shock half-life | 11.5 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0000 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 441 | 1.277 | 0.158 | 0.955 | 1.311 | 1.600 | -0.21 |
| pre-2020 | 360 | 1.263 | 0.169 | 0.955 | 1.280 | 1.600 | 0.02 |
| 2020-2021 | 24 | 1.297 | 0.054 | 1.213 | 1.280 | 1.406 | 0.54 |
| post-2022 | 57 | 1.360 | 0.042 | 1.262 | 1.367 | 1.439 | -0.65 |

### `yoy`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 429 | 0.734 | 7.102 | -19.099 | 0.933 | 26.196 | 0.31 |
| pre-2020 | 348 | 0.728 | 7.599 | -19.099 | 0.872 | 26.196 | 0.35 |
| 2020-2021 | 24 | -2.675 | 4.991 | -13.200 | -2.186 | 5.083 | -0.42 |
| post-2022 | 57 | 2.206 | 3.208 | -4.545 | 1.723 | 10.155 | 0.12 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

2 observations (0.47%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 2009-03-01 | 26.196 | 4.24 |
| 2008-11-01 | 25.959 | 4.20 |

CUSUM test on recursive residuals: p = 0.8961 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 0.47 | 0.6246 | no |
| COVID-19 shock | 0.41 | 0.6660 | no |
| 2022 tightening cycle | 1.05 | 0.3516 | no |

**no break detected at the tested dates**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | 7 | -0.265 | -0.105 | 0.0175 | 0.9765 @ h=6 |
| CPI-trim, y/y % | 12 | -0.181 | 0.096 | 0.0396 | 0.9538 @ h=12 |
| Monthly real GDP by industry, y/y % | 5 | -0.323 | -0.250 | 0.0042 | 0.9696 @ h=6 |
| Unemployment rate (SA) | 7 | 0.202 | 0.134 | 0.0262 | 0.9919 @ h=6 |
| Target for the overnight rate | -4 | 0.163 | 0.116 | 0.1147 | 0.995 @ h=12 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.26 (leads by 7 periods); Granger-causes at lag 1 (p=0.0175); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at monthly frequency · 380 overlapping observations (1995-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.887 | 0.888 | 0.002 | -2.11 | 0.999 |
| 3 | 0.654 | 0.666 | 0.013 | -2.41 | 0.988 |
| 6 | 0.379 | 0.415 | 0.036 | -2.62 | 0.977 |
| 12 | 0.047 | 0.087 | 0.040 | -2.04 | 0.982 |

Rolling 5-year correlation ranges -0.782 to 0.326 (latest 0.326) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.18 (leads by 12 periods); Granger-causes at lag 2 (p=0.0396); beats the AR benchmark out-of-sample at h=[3, 6, 12]; relationship unstable over time

Source: Valet CPI_TRIM · aligned at monthly frequency · 380 overlapping observations (1995-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.971 | 0.971 | 0.000 | -1.59 | 1.001 |
| 3 | 0.897 | 0.900 | 0.003 | -2.04 | 0.991 |
| 6 | 0.724 | 0.739 | 0.015 | -2.17 | 0.976 |
| 12 | 0.384 | 0.443 | 0.059 | -2.30 | 0.954 |

Rolling 5-year correlation ranges -0.596 to 0.688 (latest 0.447) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.32 (leads by 5 periods); Granger-causes at lag 1 (p=0.0042); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at monthly frequency · 343 overlapping observations (1998-01-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.774 | 0.779 | 0.005 | -3.09 | 0.990 |
| 3 | 0.321 | 0.352 | 0.031 | -3.10 | 0.978 |
| 6 | 0.126 | 0.179 | 0.053 | -2.84 | 0.970 |
| 12 | 0.027 | 0.046 | 0.019 | -1.25 | 1.000 |

Rolling 5-year correlation ranges -0.759 to 0.345 (latest 0.065) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.20 (leads by 7 periods); Granger-causes at lag 1 (p=0.0262); beats the AR benchmark out-of-sample at h=[1, 3, 6]; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at monthly frequency · 428 overlapping observations (1991-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.951 | 0.951 | 0.001 | 3.37 | 0.996 |
| 3 | 0.796 | 0.799 | 0.003 | 3.04 | 0.995 |
| 6 | 0.666 | 0.674 | 0.008 | 2.72 | 0.992 |
| 12 | 0.473 | 0.483 | 0.010 | 1.66 | 1.002 |

Rolling 5-year correlation ranges -0.829 to 0.792 (latest -0.502) — unstable.


### Target for the overnight rate

peak |ρ| = 0.16 (lags by 4 periods); no Granger causality (best p=0.1147); beats the AR benchmark out-of-sample at h=[12]; relationship unstable over time

Source: Valet V39079 · aligned at monthly frequency · 210 overlapping observations (2009-04-01 → 2026-09-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.990 | 0.990 | 0.000 | -0.39 | 1.001 |
| 3 | 0.931 | 0.931 | 0.000 | -0.04 | 1.002 |
| 6 | 0.785 | 0.785 | 0.000 | -0.55 | 1.003 |
| 12 | 0.433 | 0.442 | 0.009 | -1.57 | 0.995 |

Rolling 5-year correlation ranges -0.791 to 0.768 (latest 0.336) — unstable.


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
