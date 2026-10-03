# EDA — EMP_RATE_PRIME

*Generated 2026-10-03T10:24:25 · Statistics Canada · v2062952 (table 14100287)*

> Canada;Employment rate;Total - Gender;25 to 54 years;Estimate;Seasonally adjusted

## Verdict

**KEEP — informative for: CPI-trim, y/y %, Monthly real GDP by industry, y/y %, Target for the overnight rate, Total CPI inflation, y/y %, Unemployment rate (SA)**

> **What KEEP means:** the variable is not obviously useless. It passed at least one of three permissive tests for at least one target. It does NOT mean the variable belongs in the model; that is decided by backtesting it against the shortlist.
>
> **Strength of the case:** 1 clear pass (Monthly real GDP by industry, y/y %), 4 marginal passes (Total CPI inflation, y/y %; CPI-trim, y/y %; Unemployment rate (SA); Target for the overnight rate).

*Why:* Passes for 5 of 5 target(s). Strongest evidence is for Monthly real GDP by industry, y/y %: it leads it by 10 months with |ρ| = 0.34, above the 0.3 floor; it Granger-causes it (p = 0.0000 at lag 1). Marginal for Total CPI inflation, y/y %: the pass rests only on Granger, so it would not survive a stricter gate. Marginal for CPI-trim, y/y %: the pass rests only on Granger and an RMSE gain under 2%, so it would not survive a stricter gate. Marginal for Unemployment rate (SA): the pass rests only on Granger, so it would not survive a stricter gate. Marginal for Target for the overnight rate: the pass rests only on Granger, so it would not survive a stricter gate.

|  |  |
|---|---|
| Enter the model as | `diff` — first difference |
| Why | already expressed as a rate and I(1) in levels; the first difference is the change in percentage points, which is how the Bank discusses it |
| Series read as | percent (forced by --units percent) |
| Order of integration | I(1) |
| Seasonality | little seasonality — series looks seasonally adjusted or naturally smooth |
| Frequency | monthly |
| History | 36.6 years (1990-01-01 → 2026-08-01, n=440) |

**Strengths**

- beats the AR benchmark for CPI-trim, y/y % at h=[3, 12]
- leads Monthly real GDP by industry, y/y % by 10 periods (|ρ|=0.34)

**Red flags**

- 3.6% of observations are outliers

### How this verdict was reached

A variable passes for a target when ANY of the three tests below holds. Passing at least one target gives KEEP, passing none gives WEAK, and a correlation above 0.9 with something already on the shortlist downgrades KEEP to KEEP ONE.

| Test | Passes when | Threshold set in |
|---|---|---|
| Leads the target | peak \|correlation\| >= 0.3 at a positive lead | config.LEAD_CORR |
| Beats the AR benchmark | out-of-sample RMSE ratio < 1.0 at one or more horizons | relationships.oos_gain (fixed at 1.0) |
| Granger causality | lowest p-value across the tested lags < 0.05 | relationships.granger (fixed at 0.05) |

| Target | Leads | Beats AR benchmark | Granger | Result |
|---|---|---|---|---|
| Total CPI inflation, y/y % | no — ρ=0.16 at lead 10 | no — best ratio 1.005 | yes — p=0.0048 at lag 10 | PASS (marginal) |
| CPI-trim, y/y % | no — ρ=0.08 at lead 11 | yes — best ratio 0.997 (h=[3, 12]) | yes — p=0.0213 at lag 3 | PASS (marginal) |
| Monthly real GDP by industry, y/y % | yes — ρ=0.34 at lead 10 | no — best ratio 1.029 | yes — p=0.0000 at lag 1 | **PASS** |
| Unemployment rate (SA) | no — ρ=0.19 at lead -2 | no — best ratio 1.041 | yes — p=0.0000 at lag 1 | PASS (marginal) |
| Target for the overnight rate | no — ρ=-0.12 at lead -2 | no — best ratio 1.003 | yes — p=0.0033 at lag 2 | PASS (marginal) |

Passed 5 of 5 target(s) evaluated.

**What this gate does not tell you**

- The three tests are combined with OR, so any one of them alone carries a pass. The gate is tuned to avoid discarding a useful variable, so it is permissive.
- Granger causality takes the lowest p-value across every tested lag and compares it to 0.05, which inflates the false-positive rate well above 5%. Treat it as the weakest of the three tests.
- Beating the AR benchmark counts any RMSE ratio below 1.0, with no test of significance, so an improvement of a fraction of a percent counts as a win.
- A pass is marked marginal when it rests only on Granger or on an RMSE gain under 2%, with no lead. The label is for reading the result; it does not change the recommendation.
- Red flags are advisory. They never change the recommendation.

## Economic reading

### What this variable is and why it might matter

**Measures.** Share of the population aged 25 to 54 that is employed, seasonally adjusted, monthly from 1976.

**Channel.** Prime-age employment tracks labour demand without the ageing and student effects that move the participation and unemployment rates, so it is a cleaner measure of how much of the workforce is in use.

**Typical lead.** Tightness feeds into wages and core inflation over 2 to 6 quarters.

### What the results mean, target by target

*Signs come from the predictive regression: the coefficient on the variable when the target h periods ahead is regressed on the variable and the target's own current value, at the horizon where it is most significant. "Expected" is the sign the notes file says theory predicts for a rise in the variable.*

**Total CPI inflation, y/y %** (expected +, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.103 at h=1), so the data say nothing reliable about direction. Theory expects a positive sign: a higher employment rate means a tighter labour market and stronger demand.
- The correlation peaks with the variable 10 months ahead (ρ = 0.16), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.283 and 0.515 (latest 0.159) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**CPI-trim, y/y %** (expected +, observed +: matches)

- A rise in the variable is followed by a higher target 1 month later (HAC t = 2.59, p = 0.010), which is the sign theory expects: labour-market tightness feeds wages and core inflation.
- The correlation peaks with the variable 11 months ahead (ρ = 0.08), but at |ρ| below 0.3 the lead is too weak to lean on.
- The 5-year rolling correlation swings between -0.426 and 0.1 (latest 0.04) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Monthly real GDP by industry, y/y %** (expected +, observed -: insignificant)

- No horizon gives a significant sign (best HAC p = 0.056 at h=12), so the data say nothing reliable about direction. Theory expects a positive sign: more of the prime-age population working means more output.
- The correlation peaks with the variable 10 months ahead (ρ = 0.34), so it moves early enough to help a forecast.
- The 5-year rolling correlation swings between -0.448 and 0.922 (latest 0.291) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Unemployment rate (SA)** (expected -, observed -: matches)

- A rise in the variable is followed by a lower target 1 month later (HAC t = -2.67, p = 0.008), which is the sign theory expects: the employment rate rises as unemployment falls.
- The correlation peaks with the target 2 months ahead (ρ = 0.19): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.84 and 0.608 (latest -0.002) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

**Target for the overnight rate** (expected +, observed +: insignificant)

- No horizon gives a significant sign (best HAC p = 0.101 at h=6), so the data say nothing reliable about direction. Theory expects a positive sign: the Bank tightens into a tight labour market.
- The correlation peaks with the target 2 months ahead (ρ = -0.12): the variable mostly follows the target rather than predicting it.
- The 5-year rolling correlation swings between -0.417 and 0.172 (latest -0.365) and changes sign: the relationship depends on the regime, so say which regime the projection assumes.

### What the diagnostics mean

- In the form it enters the model (first difference), a shock fades by half in 0.5 months. That is fast: period-to-period moves are mostly noise, and the information is in the cumulated change, not the latest print.

## 1. Coverage, data quality and timeliness

| Measure | Value |
|---|---|
| Observations | 440 |
| Span | 1990-01-01 → 2026-08-01 |
| Frequency | monthly (median gap 31.0 days) |
| Missing periods | 0 |
| Gaps | 0 |
| Duplicate dates | 0 |
| Longest flat run | 4 |
| Last observation | 2026-08-01 (2.0 periods ago) |
| Publication lag | 34 days |

## 2. Transform choice

Transforms defined for this series: `level`, `log`, `diff`, `log_diff`, `pct`, `saar`, `yoy`, `diff2`.

Analysis below uses **`diff`** (first difference).

## 3. Stationarity and order of integration

**I(1)** — Order of integration decides VAR-in-levels vs differenced vs a cointegration setup.

| Transform | ADF p | ADF rejects unit root | KPSS p | Verdict |
|---|---|---|---|---|
| `level` | 0.5396 | no | 0.0100 | non-stationary (both tests agree) |
| `diff` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |
| `diff2` | 0.0000 | yes | 0.1000 | stationary (both tests agree) |

*ADF's null is a unit root; KPSS's null is stationarity. They agree only when the call is clean.*

## 4. Seasonality

| Measure | Value |
|---|---|
| Seasonal strength | 0.000 |
| Trend strength | 0.923 |
| Seasonal dummy F-test p | 0.2605 |
| Verdict | little seasonality — series looks seasonally adjusted or naturally smooth |

## 5. Persistence

| Measure | Value |
|---|---|
| AR(1) coefficient | 0.275 |
| Shock half-life | 0.5 periods |
| Suggested AR lags (BIC) | — |
| Ljung-Box p | 0.0000 |
| Serially correlated | yes |

*The suggested lag order is a starting point for the VAR / ARIMA specification.*

## 6. Descriptive statistics

### `level`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 440 | 80.370 | 2.718 | 72.200 | 81.100 | 85.100 | -0.59 |
| pre-2020 | 360 | 79.754 | 2.426 | 74.600 | 80.700 | 83.700 | -0.71 |
| 2020-2021 | 24 | 81.029 | 2.954 | 72.200 | 81.650 | 84.500 | -1.75 |
| post-2022 | 56 | 84.048 | 0.695 | 82.700 | 83.900 | 85.100 | -0.03 |

### `diff`

| Window | n | Mean | SD | Min | Median | Max | Skew |
|---|---|---|---|---|---|---|---|
| full | 439 | 0.013 | 0.495 | -7.500 | 0.000 | 4.200 | -7.18 |
| pre-2020 | 359 | 0.014 | 0.157 | -0.700 | 0.000 | 0.400 | -0.40 |
| 2020-2021 | 24 | 0.050 | 2.030 | -7.500 | 0.300 | 4.200 | -2.08 |
| post-2022 | 56 | -0.013 | 0.261 | -0.700 | 0.000 | 0.900 | 0.46 |

*Sub-samples are split out because 2020 distorts full-sample moments badly enough to mislead.*

## 7. Outliers and structural breaks

16 observations (3.64%) exceed a robust z-score of 4.0 using median/MAD.

| Date | Value | Robust z |
|---|---|---|
| 2020-04-01 | -7.500 | -50.59 |
| 2020-06-01 | 4.200 | 28.33 |
| 2020-03-01 | -3.400 | -22.93 |
| 2020-09-01 | 1.500 | 10.12 |
| 2020-05-01 | 1.400 | 9.44 |
| 2020-07-01 | 1.300 | 8.77 |
| 2022-02-01 | 0.900 | 6.07 |
| 2021-02-01 | 0.800 | 5.40 |
| 2022-01-01 | -0.700 | -4.72 |
| 2020-08-01 | 0.700 | 4.72 |
| 2021-09-01 | 0.700 | 4.72 |
| 2021-01-01 | -0.700 | -4.72 |

CUSUM test on recursive residuals: p = 0.2934 (no break detected).

| Candidate break | Chow F | p | Break at 5% |
|---|---|---|---|
| 2008-09 financial crisis | 0.09 | 0.9123 | no |
| COVID-19 shock | 0.69 | 0.5007 | no |
| 2022 tightening cycle | 1.29 | 0.2752 | no |

**no break detected at the tested dates**

## 8. Relationship to the policy targets

Positive lead means the variable moves *before* the target, which is what makes it useful for forecasting rather than merely describing.

| Target | Peak lead | Peak ρ | Contemp. ρ | Granger p | Best OOS RMSE ratio |
|---|---|---|---|---|---|
| Total CPI inflation, y/y % | 10 | 0.161 | 0.048 | 0.0048 | 1.0049 @ h=12 |
| CPI-trim, y/y % | 11 | 0.081 | -0.017 | 0.0213 | 0.9972 @ h=3 |
| Monthly real GDP by industry, y/y % | 10 | 0.339 | 0.206 | 0.0000 | 1.0286 @ h=12 |
| Unemployment rate (SA) | -2 | 0.189 | -0.051 | 0.0000 | 1.0411 @ h=12 |
| Target for the overnight rate | -2 | -0.121 | -0.053 | 0.0033 | 1.0027 @ h=12 |

*An RMSE ratio below 1 means the variable beat an AR benchmark on data the regression had not seen.*

### Total CPI inflation, y/y %

peak |ρ| = 0.16 (leads by 10 periods); Granger-causes at lag 10 (p=0.0048); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet STATIC_TOTALCPICHANGE · aligned at monthly frequency · 380 overlapping observations (1995-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.887 | 0.888 | 0.001 | 1.63 | 1.017 |
| 3 | 0.654 | 0.655 | 0.001 | 1.31 | 1.007 |
| 6 | 0.379 | 0.384 | 0.005 | 1.30 | 1.016 |
| 12 | 0.047 | 0.051 | 0.004 | 0.85 | 1.005 |

Rolling 5-year correlation ranges -0.283 to 0.515 (latest 0.159) — unstable.


### CPI-trim, y/y %

peak |ρ| = 0.08 (leads by 11 periods); Granger-causes at lag 3 (p=0.0213); beats the AR benchmark out-of-sample at h=[3, 12]; relationship unstable over time

Source: Valet CPI_TRIM · aligned at monthly frequency · 380 overlapping observations (1995-01-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.971 | 0.971 | 0.000 | 2.59 | 1.002 |
| 3 | 0.897 | 0.898 | 0.001 | 1.98 | 0.997 |
| 6 | 0.724 | 0.727 | 0.003 | 1.33 | 1.000 |
| 12 | 0.384 | 0.392 | 0.009 | 1.28 | 1.000 |

Rolling 5-year correlation ranges -0.426 to 0.1 (latest 0.04) — unstable.


### Monthly real GDP by industry, y/y %

peak |ρ| = 0.34 (leads by 10 periods); Granger-causes at lag 1 (p=0.0); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v65201210 (36-10-0434-01) · aligned at monthly frequency · 343 overlapping observations (1998-01-01 → 2026-07-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.774 | 0.786 | 0.012 | 1.63 | 1.238 |
| 3 | 0.321 | 0.321 | 0.000 | 0.36 | 1.054 |
| 6 | 0.126 | 0.132 | 0.007 | 1.10 | 1.063 |
| 12 | 0.027 | 0.043 | 0.015 | -1.91 | 1.029 |

Rolling 5-year correlation ranges -0.448 to 0.922 (latest 0.291) — unstable.


### Unemployment rate (SA)

peak |ρ| = 0.19 (lags by 2 periods); Granger-causes at lag 1 (p=0.0); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: StatCan v2062815 (14-10-0287-01) · aligned at monthly frequency · 439 overlapping observations (1990-02-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.950 | 0.961 | 0.011 | -2.67 | 1.260 |
| 3 | 0.793 | 0.799 | 0.005 | -1.52 | 1.137 |
| 6 | 0.655 | 0.656 | 0.001 | -0.63 | 1.095 |
| 12 | 0.453 | 0.454 | 0.002 | -0.65 | 1.041 |

Rolling 5-year correlation ranges -0.84 to 0.608 (latest -0.002) — unstable.


### Target for the overnight rate

peak |ρ| = 0.12 (lags by 2 periods); Granger-causes at lag 2 (p=0.0033); does not beat the AR benchmark out-of-sample; relationship unstable over time

Source: Valet V39079 · aligned at monthly frequency · 209 overlapping observations (2009-04-01 → 2026-08-01).

| Horizon | AR R² | AR + variable R² | Incremental R² | HAC t | OOS RMSE ratio |
|---|---|---|---|---|---|
| 1 | 0.990 | 0.990 | 0.000 | 1.38 | 1.166 |
| 3 | 0.931 | 0.931 | 0.000 | 1.56 | 1.024 |
| 6 | 0.785 | 0.786 | 0.001 | 1.64 | 1.012 |
| 12 | 0.433 | 0.436 | 0.004 | 1.26 | 1.003 |

Rolling 5-year correlation ranges -0.417 to 0.172 (latest -0.365) — unstable.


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
