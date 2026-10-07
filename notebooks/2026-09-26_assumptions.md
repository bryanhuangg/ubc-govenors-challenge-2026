# Assumptions behind the September 2026 SBVAR notebooks

Covers the three notebooks below and nothing later. A new batch of notebooks
gets its own dated file like this one.

| Notebook | Question | Model(s) | Sample | Folds |
|---|---|---|---|---|
| `2026-09-24_sbvar.ipynb` | Baseline six-variable SBVAR: forecast, impulse responses, lag ablation | bsvars | 1996Q2-2026Q1 | 73 |
| `2026-09-24_model_ablation.ipynb` | SBVAR vs reduced-form BVAR vs least-squares SVAR at 1, 2, 4, 8 lags | bsvars, BVAR, vars | 1996Q2-2026Q1 | 73 |
| `2026-09-26_variable_ablation.ipynb` | Headline CPI instead of CPI-trim, and the other one-at-a-time variable swaps | bsvars | 2001Q1-2026Q1 | 54 |

**Rerun on 2026-10-06.** `bsvars::forecast()` left lags 2 to p at their last
observed values beyond the first forecast quarter (bsvars issue #159), so every
bsvars forecast here with two or more lags was wrong from two quarters out.
`src/models/bsvars_fit.R` now simulates the forecasts itself and the four
September notebooks were rerun. BVAR and least-squares results are identical;
the SBVAR backtests improved at long horizons, the variable ablation's
conclusions changed (see its reading), and the BVAR-for-forecasts reading of
the model ablation stands. Impulse responses were not affected.

## The assumptions

Everything below is a choice, not a fact. The ones marked **(matters)** were
shown to move the results materially in one of the notebooks; the rest were
not tested. Where two notebooks differ, it says so.

### Data

- **Latest vintages, not real time.** Every series is as published today. The
  output gap is the Bank's *current* MPR estimate for every past quarter, not
  what it believed at the time, and CPI, GDP and unemployment are revised
  series. Backtest scores are therefore optimistic relative to a live
  forecast. No real-time database exists in the repo.
- **Quarterly frequency.** Monthly and daily series are averaged within the
  quarter; series already quarterly (output gap, GDP) are taken as is. A
  partial current quarter is dropped rather than averaged over two months.
- **Units.** BCPI, its energy sub-index, USD/CAD and CEER enter as 100 × log
  of the level, so differences read as percent and a shock response of 5 is
  about 5%. CPI-trim and total CPI enter as the year-over-year percent change
  Valet publishes, not as index levels. Unemployment, the policy rate, bond
  yields and the output gap enter as levels in percent; GDP growth as the
  annualised quarter-on-quarter percent change.
- **No differencing.** BCPI and the exchange rate are unit-root series kept in
  levels, in the Bayesian-VAR tradition (the prior shrinks them toward a
  random walk rather than imposing it). A levels-versus-differences check was
  discussed and not run. **(untested; the wide long-horizon bands suggest it
  matters)**
- **Two splices.** The policy rate before 2009 is the StatCan Bank rate minus
  25 bp, valid because the Bank rate has been the top of the operating band
  since February 1996; the sample starts in 1996Q2 for that reason. USD/CAD is
  StatCan's monthly average to April 2017, then Valet's. Both agree in their
  overlaps to within rounding.
- **Sample.** 1996Q2-2026Q1 (120 quarters) in the two 24 September
  notebooks. The 26 September notebook uses the common sample where every
  alternative exists, 2001Q1-2026Q1 (101 quarters), because the bond yields
  start in 2001; its numbers are not comparable in level with the earlier
  notebooks, and every variant, the baseline included, scores worse at long
  horizons on it. **(matters)**
- **Only Canadian variables plus world commodity prices.** No US or global
  activity, no US rates, no inflation expectations, no fiscal variables. The
  small-open-economy block is BCPI alone.
- **Seasonality** is handled by the sources (SA unemployment, GDP, output gap)
  or by the year-over-year transform (CPI). Nothing is seasonally adjusted in
  the repo.

### Model

- **Six variables, one ordering.** BCPI, output gap, unemployment, CPI-trim,
  policy rate, USD/CAD, slow to fast. Swaps in the 26 September notebook keep
  the slot's position.
- **Recursive (Cholesky) identification in that order.** A variable does not
  respond within the quarter to shocks of the variables ordered after it. So
  commodity prices respond to no Canadian shock in the quarter; the policy
  rate responds within the quarter to the gap, unemployment and inflation but
  not to the exchange rate; the exchange rate responds to everything. This is
  contemporaneous only: at lags every variable can affect every other, so
  BCPI is *not* block-exogenous. Sign restrictions are not used. **(untested;
  it fixes the impulse responses, not the forecasts)**
- **Linear, constant coefficients within an estimation window.** No regime
  switching, no time-varying parameters, no dummies for the pandemic or the
  zero lower bound, no trend. A constant is included.
- **Gaussian, homoskedastic structural shocks** with unit variance. bsvars
  offers stochastic-volatility and Student-t variants; the homoskedastic one
  is used.
- **Four lags** in the SBVAR and variable-ablation notebooks. The model
  ablation tried 1, 2, 4 and 8. **(matters little for the Bayesian models at
  short horizons; matters a lot for least squares)**
- **Priors, bsvars.** The package's hierarchical Minnesota-type prior with
  its default hyperpriors; the overall shrinkage is estimated from each
  window rather than set. Own-lag prior mean is a random walk for BCPI, the
  policy rate or yield and the exchange rate, and zero (`stationary`) for the
  output gap, unemployment and the inflation measure. Each series is
  standardised inside the estimation window before fitting and mapped back
  afterwards, because bsvars' prior precision ignores regressor scale.
  **(matters: on raw data the large series got no shrinkage and forecasts
  exploded; tightening the hyperprior was tried and helped only a little)**
- **Priors, BVAR.** The package's Minnesota prior with its default
  hyperpriors on the overall tightness (mode 0.2, estimated by
  Metropolis-Hastings). The prior scale per series is the residual standard
  deviation of a least-squares AR(p), not the package's ARIMA auto-mode,
  which fails on short windows with many lags. Own-lag prior means as for
  bsvars. **(matters: the auto-mode failure made an 8-lag run look twice as
  good as it was)**
- **Least squares (vars).** OLS with a constant, no shrinkage. Its SVAR is
  the same Cholesky ordering and affects only impulse responses; its
  forecasts are the OLS VAR's.
- **Posterior summaries.** Point forecasts are posterior medians (a few
  explosive draws on a short window wreck the mean). Bands are posterior
  quantiles of the predictive draws: 68% and 90%. Full-sample fits use 5000
  kept draws after 1000 burn-in; backtest folds use 1000 after 500, so
  backtest paths carry a little more simulation noise. Seeds are fixed, so
  reruns reproduce the numbers.
- **Impulse-response scaling.** Responses to one-standard-deviation shocks
  are rescaled linearly to +100 bp (policy) or +10% (commodity) using the
  impact response of the shocked variable. Bands are 68% posterior intervals.
- **Forecasts are unconditional.** No judgment, no conditioning on a policy
  path, no scenario. The 8-quarter fan is what the estimated dynamics imply
  from the last observed quarter.

### Backtest

- **Walk-forward with a fixed 40-quarter window**, refit every quarter, no
  embargo, horizons 1 to 8. Not an expanding window: each fit sees exactly
  ten years. Origins run from 2006Q1 to 2024Q1 (73 folds) on the 1996
  sample and from 2010Q4 to 2024Q1 (54 folds) on the 2001 sample. The last
  origin is set by needing the 8-quarter outcome to exist. **(matters: a
  six-variable VAR(4) has 25 coefficients per equation on 36 observations,
  which is why shrinkage decides everything)**
- **Each horizon column scores a different set of quarters.** The 1-quarter
  column covers outcomes 2006Q2-2024Q2, the 8-quarter column 2008Q1-2026Q1.
  The 2021-2023 inflation surge dominates the long-horizon errors for every
  model.
- **Target.** CPI-trim in every run except the headline variant, which
  forecasts total CPI and is scored against total CPI's own benchmarks. A
  variant that changes the target is compared by ratio to no-change, not in
  pp.
- **Benchmarks.** The framework's seasonal random walk (same quarter a year
  earlier, which at horizons 4 and 8 is the last observation, the no-change
  forecast) and an AR(4) on the target alone. The 10-year mean and the MPR
  benchmark are only in the baseline notebook's full-slate run; the MPR file
  does not exist yet, so that benchmark logs `DATA_UNAVAILABLE`. **(matters:
  the AR(4) on a 40-quarter window is weak at long horizons, so ratios
  against it flatter every model; no-change is the honest yardstick)**
- **Scoring.** RMSFE per horizon across folds, in pp of the target. A model
  is scored on the folds where its fit succeeded; every row now reports
  `folds fitted` and all final runs fitted every fold. Diebold-Mariano tests
  pair only folds both sides fitted, with a Newey-West variance, and use
  0.05 as the significance line. MASE's scaling uses the whole panel rather
  than each fold's window (a known framework limitation, not used in the
  notebooks' tables).
- **Only the rolling backtest** is used in the two ablations; the Monte
  Carlo null test (unseeded) runs only in the baseline notebook's full-slate
  cell.

### Things assumed away

- No real-time vintages, no MPR benchmark, no conditioning on the Bank's own
  projection.
- No cointegration or error-correction structure; no test of levels versus
  differences for the two unit-root series.
- No sign restrictions, no block exogeneity at lags, no foreign block beyond
  BCPI.
- No hyperparameter tuning of the priors beyond the fixes noted above; the
  packages' defaults stand.
- No combination of models; the "BVAR for forecasts, bsvars for structure"
  suggestion is a reading of the ablation, not something estimated jointly.
