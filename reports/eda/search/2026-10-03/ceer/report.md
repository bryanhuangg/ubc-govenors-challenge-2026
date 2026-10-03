# EDA — CEER

*Generated 2026-10-03T10:21:42 · Bank of Canada Valet · CEER_BROADNM*

> The monthly value of the nominal Canadian effective exchange rate (CEER) index, calculated using a weighted average of bilateral exchange rates against a basket of major trading partners’ currencies. The index is set to 100 for the base year 1999.

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Target for the overnight rate, Total CPI inflation, y/y %, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 3 clear passes (Total CPI inflation, y/y %; CPI-trim, y/y %; Monthly real GDP by industry, y/y %), 2 marginal passes (Unemployment rate (SA); Target for the overnight rate).

*Why:* Passes for 5 of 5 target(s). Strongest evidence is for Monthly real GDP by industry, y/y %: it leads it by 5 months with |ρ| = 0.33, above the 0.3 floor; it beats the AR benchmark out of sample at h=[1, 3, 6, 12] (best RMSE ratio 0.961, a 3.9% gain); it Granger-causes it (p = 0.0057 at lag 1). Also a clear pass for Total CPI inflation, y/y %; CPI-trim, y/y %. Marginal for Unemployment rate (SA): the pass rests only on an RMSE gain under 2%, so it would not survive a stricter gate. Marginal for Target for the overnight rate: the pass rests only on an RMSE gain under 2%, so it would not survive a stricter gate.

|  |  |
|---|---|
| Enter the model as | `yoy` — % change, year over year |
| Why | I(1) in levels; y/y is stationary and is the presentation convention |
| Series read as | index or price level (forced by --units index) |
| Order of integration | I(1) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | monthly |
| History | 27.7 years (1999-01-01 → 2026-09-01, n=333) |

**Strengths**

- beats the AR benchmark for Total CPI inflation, y/y % at h=[6, 12]
- beats the AR benchmark for CPI-trim, y/y % at h=[3, 6, 12]
- leads Monthly real GDP by industry, y/y % by 5 periods (|ρ|=0.33)
- beats the AR benchmark for Monthly real GDP by industry, y/y % at h=[1, 3, 6, 12]
- beats the AR benchmark for Unemployment rate (SA) at h=[1, 3, 6, 12]
- beats the AR benchmark for Target for the overnight rate at h=[1, 12]

### How this verdict was reached

A variable passes for a target when ANY of the three tests below holds. Passing at least one target gives KEEP, passing none gives WEAK, and a correlation above 0.9 with something already on the shortlist downgrades KEEP to KEEP ONE.

| Test | Passes when | Threshold set in |
|---|---|---|
| Leads the target | peak \|correlation\| >= 0.3 at a positive lead | config.LEAD_CORR |
| Beats the AR benchmark | out-of-sample RMSE ratio < 1.0 at one or more horizons | relationships.oos_gain (fixed at 1.0) |
| Granger causality | lowest p-value across the tested lags < 0.05 | relationships.granger (fixed at 0.05) |

| Target | Leads | Beats AR benchmark | Granger | Result |
|---|---|---|---|---|
| Total CPI inflation, y/y % | no — ρ=0.24 at lead 11 | yes — best ratio 0.978 (h=[6, 12]) | no — p=0.0744 at lag 1 | **PASS** |
| CPI-trim, y/y % | no — ρ=-0.18 at lead -3 | yes — best ratio 0.953 (h=[3, 6, 12]) | yes — p=0.0143 at lag 2 | **PASS** |
| Monthly real GDP by industry, y/y % | yes — ρ=0.33 at lead 5 | yes — best ratio 0.961 (h=[1, 3, 6, 12]) | yes — p=0.0057 at lag 1 | **PASS** |
| Unemployment rate (SA) | no — ρ=0.35 at lead -11 | yes — best ratio 0.992 (h=[1, 3, 6, 12]) | no — p=0.1082 at lag 1 | PASS (marginal) |
| Target for the overnight rate | no — ρ=-0.27 at lead -4 | yes — best ratio 0.987 (h=[1, 12]) | no — p=0.1860 at lag 5 | PASS (marginal) |

Passed 5 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** Trade-weighted index of the Canadian dollar against the currencies of Canada's trading partners, nominal, 1999 onward. A rise is a stronger Canadian dollar, the opposite sign to USD/CAD.

**Channel.** The same pass-through and competitiveness channel as USD/CAD, measured against all partners rather than the US alone. Because it is signed the other way, every expected sign flips relative to USD/CAD.

**Typical lead.** Pass-through to consumer prices is small and spread over 1 to 2 years.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected -, observed +: contradicts)

- A rise in the variable is followed by a higher target 12 months later (HAC t = 2.40, p = 0.016). **Counter-intuitive:** theory expects a negative sign (a stronger dollar makes imports cheaper (pass-through)). The usual explanation: the dollar strengthens with oil, and dearer gasoline raises headline directly. Expect a Q&A question on this.
- The correlation peaks with the variable 11 months ahead (ρ = 0.24), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.219 and 0.457 (latest 0.188) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected -, observed +: contradicts)

- A rise in the variable is followed by a higher target 12 months later (HAC t = 2.38, p = 0.017). **Counter-intuitive:** theory expects a negative sign (cheaper imports reach core goods prices slowly). The usual explanation: a stronger dollar often reflects a positive terms-of-trade shock that lifts demand and core inflation. Expect a Q&A question on this.
- The correlation peaks with the target 3 months ahead (ρ = -0.18): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.721 and 0.419 (latest 0.074) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected ?, observed +: ambiguous)

- A rise in the variable is followed by a higher target 3 months later (HAC t = 3.52, p = 0.000). Theory is ambiguous here: appreciation hurts net exports (negative) but usually reflects rising commodity income (positive). The data side with the positive channel over this sample.
- The correlation peaks with the variable 5 months ahead (ρ = 0.33), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.287 and 0.741 (latest 0.504) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected ?, observed -: ambiguous)

- A rise in the variable is followed by a lower target 1 month later (HAC t = -2.45, p = 0.014). Theory is ambiguous here: lost competitiveness raises unemployment while the terms-of-trade gain behind the appreciation lowers it. The data side with the negative channel over this sample.
- The correlation peaks with the target 11 months ahead (ρ = 0.35): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.596 and 0.834 (latest 0.191) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected ?, observed +: ambiguous)

- A rise in the variable is followed by a higher target 12 months later (HAC t = 2.02, p = 0.043). Theory is ambiguous here: a stronger dollar lowers inflation and argues for easing (negative), but the dollar strengthens when the Bank is tightening relative to others (positive). The data side with the positive channel over this sample.
- The correlation peaks with the target 4 months ahead (ρ = -0.27): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.821 and 0.687 (latest -0.54) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (% change, year over year), a shock fades by half in 9.5 months. Shocks are moderately persistent and play out within about a year.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 333 |
| Span | 1999-01-01 → 2026-09-01 |
| Frequency | monthly (median gap 31.0 days) |
| Missing periods | 0 |
| Gaps | 0 |
| Duplicate dates | 0 |
| Longest flat run | 1 |
| Last observation | 2026-09-01 (1.0 periods ago) |
| Publication lag | — |

## 2. Transform choice

Transforms defined for this series: `level`, `log`, `diff`, `log_diff`, `pct`, `saar`, `yoy`, `diff2`.

Analysis below uses **`yoy`** (% change, year over year).

## 3. Stationarity and order of integration

**I(1)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.2705 | no | 0.0197 | non-stationary (both tests agree) |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.018 |
| Trend strength | 0.941 |
| Seasonal dummy F-test p | 0.0993 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.930 |
| Shock half-life | 9.5 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0000 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 333 | 118.856 | 11.561 | 96.690 | 117.360 | 142.680 | -0.01 |
| pre-2020 | 252 | 119.352 | 13.106 | 96.690 | 117.745 | 142.680 | -0.12 |
| 2020-2021 | 24 | 119.124 | 3.313 | 113.300 | 118.585 | 125.000 | 0.03 |
| post-2022 | 57 | 116.553 | 3.385 | 111.110 | 116.390 | 123.880 | 0.65 |

### `yoy`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 321 | 0.610 | 5.695 | -17.083 | -0.175 | 18.555 | 0.19 |
| pre-2020 | 240 | 0.952 | 6.316 | -17.083 | 0.056 | 18.555 | 0.04 |
| 2020-2021 | 24 | 2.461 | 3.068 | -1.143 | 1.571 | 9.342 | 0.72 |
| post-2022 | 57 | -1.611 | 2.058 | -5.663 | -1.417 | 2.919 | -0.05 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

2 observations (0.62%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 2010-03-01 | 18.555 | 4.30 |
| 2010-04-01 | 18.159 | 4.21 |

CUSUM test on recursive residuals: p = 0.3992 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 0.56 | 0.5720 | no |
| COVID-19 shock | 0.43 | 0.6500 | no |
| 2022 tightening cycle | 1.55 | 0.2138 | no |

**no break detected at the tested dates**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | 11 | 0.242 | 0.055 | 0.0744 | 0.978 @ h=12 |
| CPI-trim, y/y % | -3 | -0.181 | -0.167 | 0.0143 | 0.9528 @ h=12 |
| Monthly real GDP by industry, y/y % | 5 | 0.334 | 0.250 | 0.0057 | 0.9611 @ h=6 |
| Unemployment rate (SA) | -11 | 0.351 | 0.070 | 0.1082 | 0.9921 @ h=6 |
| Target for the overnight rate | -4 | -0.273 | -0.219 | 0.1860 | 0.9874 @ h=12 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.24 (leads by 11 periods); no Granger causality (best p=0.0744); beats the AR benchmark out-of-sample at h=[6, 12]; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at monthly frequency · 320 overlapping observations (2000-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.888 | 0.889 | 0.001 | 1.63 | 1.005 |
| 3 | 0.656 | 0.663 | 0.007 | 1.69 | 1.009 |
| 6 | 0.375 | 0.403 | 0.028 | 2.03 | 0.989 |
| 12 | 0.043 | 0.091 | 0.048 | 2.40 | 0.978 |

Rolling 5-year correlation ranges -0.219 to 0.457 (latest 0.188) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.18 (lags by 3 periods); Granger-causes at lag 2 (p=0.0143); beats the AR benchmark out-of-sample at h=[3, 6, 12]; relationship unstable over time

Source: Valet CPI_TRIM · aligned at monthly frequency · 320 overlapping observations (2000-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.970 | 0.970 | 0.000 | 1.35 | 1.006 |
| 3 | 0.892 | 0.895 | 0.003 | 1.90 | 0.999 |
| 6 | 0.702 | 0.719 | 0.017 | 2.03 | 0.984 |
| 12 | 0.340 | 0.408 | 0.069 | 2.38 | 0.953 |

Rolling 5-year correlation ranges -0.721 to 0.419 (latest 0.074) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.33 (leads by 5 periods); Granger-causes at lag 1 (p=0.0057); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at monthly frequency · 319 overlapping observations (2000-01-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.763 | 0.768 | 0.006 | 3.38 | 0.989 |
| 3 | 0.292 | 0.325 | 0.033 | 3.52 | 0.976 |
| 6 | 0.097 | 0.165 | 0.068 | 3.38 | 0.961 |
| 12 | 0.061 | 0.117 | 0.056 | 2.71 | 0.972 |

Rolling 5-year correlation ranges -0.287 to 0.741 (latest 0.504) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.35 (lags by 11 periods); no Granger causality (best p=0.1082); beats the AR benchmark out-of-sample at h=[1, 3, 6, 12]; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at monthly frequency · 320 overlapping observations (2000-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.872 | 0.873 | 0.001 | -2.45 | 0.997 |
| 3 | 0.490 | 0.495 | 0.005 | -1.69 | 0.997 |
| 6 | 0.251 | 0.267 | 0.016 | -1.77 | 0.992 |
| 12 | 0.041 | 0.062 | 0.021 | -1.66 | 0.993 |

Rolling 5-year correlation ranges -0.596 to 0.834 (latest 0.191) — unstable.


### Target for the overnight rate

peak |ρ| = 0.27 (lags by 4 periods); no Granger causality (best p=0.186); beats the AR benchmark out-of-sample at h=[1, 12]; relationship unstable over time

Source: Valet V39079 · aligned at monthly frequency · 210 overlapping observations (2009-04-01 → 2026-09-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.990 | 0.990 | 0.000 | 1.44 | 1.000 |
| 3 | 0.931 | 0.931 | 0.000 | 1.03 | 1.002 |
| 6 | 0.785 | 0.787 | 0.002 | 1.78 | 1.000 |
| 12 | 0.433 | 0.450 | 0.017 | 2.02 | 0.987 |

Rolling 5-year correlation ranges -0.821 to 0.687 (latest -0.54) — unstable.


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
