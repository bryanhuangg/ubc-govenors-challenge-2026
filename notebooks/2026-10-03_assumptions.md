# Assumptions behind the October 2026 model search

Covers `2026-10-03_model_search.ipynb` and nothing else. The September
assumptions file still governs the three September notebooks; everything
below that is not restated there is new.

The notebook consolidates four runs made on 3 October 2026: the greedy
variable search scored on CPI-trim, the structural grid scored on CPI-trim,
and both again scored on total CPI. The rules for each were written here
before that run started, and the two places where a rule had to be
clarified after seeing results are recorded under "What was clarified
afterwards". The final consolidated runs use one sample and one set of
horizons for both targets so the tables are like for like.

| Part | Question | Model | Sample | Folds |
|---|---|---|---|---|
| Screen | Which tracker series are not obviously useless? | EDA screener, no model | per series | n/a |
| Variable search | Which candidates earn a slot in the forecasting model? | BVAR(4) | 1996Q2-2026Q1, horizons 1-12 | 69 (52 select, 17 confirm) |
| Structural grid | Activity measure, lags, foreign block, expectations, in the structural estimator | bsvars, plus BVAR(4) comparisons | 1997Q1-2026Q1, horizons 1-12 | 66 (53 select, 13 confirm) |
| Rate slot | Policy rate against yields | BVAR(4) | 2001Q1-2026Q1, horizons 1-8 | 54 (37 select, 17 confirm) |

Each part runs once with CPI-trim as the scored series and once with total
CPI, except the rate slot (trim only).

## The rule, fixed before the first run

1. **Round 1.** The six-variable baseline (the September model with the
   scored inflation series in the inflation slot); the baseline with each
   non-target variable dropped; the two alternative output gaps swapped
   into the activity slot; and each candidate added as a seventh variable.
   The other inflation series is one of the candidates.
2. **Advance.** A swap or add-one variant advances if, on the *selection
   folds*, its RMSFE ratio to no-change is below the baseline's at **every**
   horizon from 4 to 8. Of those, the best three by the mean ratio over
   horizons 4 to 8 go to round 2.
3. **Round 2.** Each advancing variant plus one more candidate (an add, or a
   gap swap if the gap is still the baseline's). Duplicate variable sets run
   once.
4. **Pick.** The swap or add variant with the lowest mean ratio over
   horizons 4 to 8 on the selection folds, across both rounds, that also
   beats the baseline on the *confirmation folds*. If no variant clears
   both, the baseline stands. Drop-one variants are diagnostics of the
   current slots, not candidates.
5. **Grid.** The same test and pick against the grid's reference cell (gap,
   no expectations, 4 lags, BCPI endogenous): advance on every scoring
   horizon, confirm on the held-out folds, lowest selection score wins.
6. **Reported but never used to choose:** horizons 1 to 3, the mean over
   horizons 4 to 12, the AR(4) benchmark, Diebold-Mariano p-values.

**Selection folds** are origins up to 2019Q4; **confirmation folds** are
origins from 2020Q1 to the last origin the horizon allows (2023Q1 with
12-quarter outcomes). The confirmation outcomes cover the 2021-23 surge and
the disinflation. That is a hard test and it is meant to be.

## Why these rules

- **No-change, not AR(4).** September found the AR(4) on a 40-quarter window
  weak at long horizons, so ratios to it flatter every model. At horizons 4
  and 8 the seasonal random walk is the last observation, the forecast the
  Bank's own fan charts are judged against.
- **Horizons 4 to 8 decide.** The projection is two to three years out, and
  short-horizon skill is mostly persistence that every variant has. The
  challenge asks for three years, so horizons run to 12 and the 4-to-12 mean
  is reported, but the pre-registered score stays at 4 to 8 so results are
  comparable with the first runs.
- **Every horizon, not the mean.** With 25 to 40 variants and a 5%
  significance line, two or three would beat the baseline by luck on one
  horizon. Requiring all five is a cheap multiple-comparison guard.
- **Hold out the confirmation folds.** The selection rule is applied to many
  variants, so the best one's selection score is biased up. Its score on
  folds that never entered the selection is the number to believe.
- **Greedy.** Interaction effects between candidates are possible but we
  have no power to detect them on this many folds. Round 2 catches the
  first-order ones.
- **Two targets.** The participant guidelines ask for "CPI inflation" over
  three years and the inflation target is 2% on total CPI; the Bank reads
  CPI-trim for underlying inflation and the September model was built as
  its reaction function. Both are run so the notebook can say which
  variables are forecast variables and which are story variables.

## Data

Everything in the September file holds (latest vintages, quarterly means,
units, splices, no differencing of unit-root series). In addition:

- **Candidates** are the top two tiers of the 2026-10-03 EDA ranking
  (`reports/eda/2026-10-03_variable_search/ranking.md`) with history to the
  mid-1990s: integrated and extended-multivariate-filter output gaps (as
  swaps), new housing prices (y/y), Consensus and bond-implied inflation
  expectations (levels), FAM-IO, US real GDP, labour force and manufacturing
  employment (100 × log levels), and the other inflation series.
- **Left out, and why.** EI beneficiaries produced explosive paths under the
  zero own-lag prior in the first trim search (confirmation ratio 7.6) and
  needs a different transform before it can be judged; leaving it out also
  moves the common sample from 1998 to 1996Q2. Job vacancies, the condo price
  index and the BOS future-employment balance start in 2015-17, too short
  for a 40-quarter window. The OECD producer-price series on FRED are stale.
  GSCPI, every wage measure, both unit labour costs, the IPPI, population and
  the long yields had no clear pass in the screen. Brent and BCPI energy are
  the commodity-slot swap already run in September.
- **Grid series.** Monthly real GDP (100 × log, quarterly mean) is the
  activity measure that reaches the latest quarter; the Bank's output gaps
  update only with each MPR, so a panel that includes one ends at the last
  MPR quarter. US GDP needs `FRED_API_KEY` (environment or `.env`).
- **Yields** start in 2001, so the rate-slot check runs on 2001Q1-2026Q1 with
  the term spread defined as the 10-year yield minus the policy rate.

## Model

- **BVAR(4), reduced form, for the search.** It forecast best in the
  September model ablation and needs no causal ordering, so a new variable
  can be added without deciding where it sits. Minnesota prior with the
  package defaults; prior scale from an AR(p) residual standard deviation;
  own-lag prior mean zero for the inflation series, the gaps, GDP growth,
  unemployment, the expectations series and the y/y growth rates, random
  walk for the levels. 1000 draws after 500 burn-in per fold, seed fixed,
  posterior median.
- **bsvars for the grid**, standardised inside the window, default
  hyperpriors, same draws. Grid dimensions: activity slot (integrated gap,
  quarterly GDP growth, monthly GDP), expectations (with or without
  Consensus), lags (2 or 4), foreign block (BCPI endogenous and ordered
  first; BCPI exogenous; BCPI and US GDP exogenous). **Exogenous series are
  held at their last value over the forecast horizon**: the no-change
  assumption, so the backtest stays an honest forecast. Conditioning on the
  realised path would be a scenario evaluation and is left for the scenario
  notebooks.
- **Ordering**, slow to fast: foreign prices, activity, labour, inflation
  (trim before total when both are in), expectations, policy rate, exchange
  rate. Expectations sit after inflation and before the policy rate because
  they respond to inflation within the quarter and the Bank responds to both.
- **Seven or eight variables on a 40-quarter window** means 29 to 33
  coefficients per equation on 36 observations. The prior does almost all
  the work, which is the point of a BVAR, but a candidate can fail simply
  because the window is too short to learn its coefficients. **(untested: a
  60-quarter window would halve the folds)**

## Backtest

- Walk-forward, 40-quarter window, refit every quarter, no embargo,
  benchmarks no-change and AR(4), as in September. Horizons 1 to 12.
- Run through `backtesting.quick_run`, which keeps the per-fold errors so
  the selection/confirmation split is made after the fact from one run.
  Fold errors are cached under `reports/model_search/`.
- Variants run in parallel processes with one BLAS thread each. The
  estimators are seeded, so the parallel run reproduces the serial one.

## What was clarified afterwards

- The first draft of the pick rule did not say drop-one variants were
  diagnostics rather than candidates; the first notebook's code took the
  global minimum, which was the baseline without BCPI, and it failed the
  confirmation check. The rule now says so and both readings were reported.
- In the first trim grid the best advancing cell failed confirmation by one
  thousandth, so the pick fell to the next advancing cell. The rule already
  allowed this; it is recorded because it is the kind of knife edge that
  should make nobody confident in a single cell.

## What the runs showed mattered

- **The confirmation split.** Under the trim target the best selection score
  of all (the baseline without BCPI) was the worst on the confirmation folds;
  the best confirmation scores (US GDP, house prices) were poor on selection.
  Choosing on either set alone would have picked a different model.
- **The estimator, above everything in the grid.** Every bsvars cell forecast
  worse than the BVAR after 2020 under both targets, and over horizons 4 to
  12 the bsvars confirmation ratios run 1.5 to 10 against about 0.98 for the
  BVAR gap cells. bsvars for structure, BVAR for forecasts.
- **Target changes the addition, not the structure.** Consensus expectations
  helped trim at every horizon on both fold sets and are neutral for
  headline; CPI-trim hurts a headline model as a regressor. The gap's
  robustness, the GDP-growth trap and the lag result repeat under both.
- **Headline beats no-change after 2020; trim did not.** Energy is a
  forecastable part of headline through commodity prices and the exchange
  rate.
- **Prior own-lag means.** A y/y growth rate with one outlier regime (EI
  beneficiaries in 2020) extrapolates under a zero own-lag prior mean.
- **The gap's lag.** Monthly GDP in place of the gap costs about 3% on the
  confirmation folds and helps horizons 1 to 3; quarterly GDP growth is the
  best selection score and the worst confirmation score under both targets.

## Things assumed away

- No real-time vintages (the real-time MPR gap starts in 2011 and was not
  used). No MPR benchmark. No model combination. No search over prior
  tightness or window length alongside the variables. No interaction beyond
  pairs. No other confirmation split was tried.
