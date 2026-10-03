# Assumptions behind the October 2026 model search

Covers `2026-10-03_model_search.ipynb` and nothing else. The September
assumptions file still governs the three September notebooks; everything
below that is not restated there is new.

| Part | Question | Model | Sample | Folds |
|---|---|---|---|---|
| Screen | What does each tracker series look like, and can it be backtested? | EDA screener, no model | per series | n/a |
| Round 1, group A | Does any series with history to 1998 help as a seventh variable? | BVAR(4) | 1998Q1-2026Q1, horizons 1-12 | 62 (49 select, 13 confirm) |
| Round 1, group B | Same for the yields and other 2001-start series | BVAR(4) | 2001Q1-2026Q1, horizons 1-12 | 50 (37 select, 13 confirm) |
| Round 2 and pick | Do pairs of helpers help more? | BVAR(4) | group A sample | as group A |
| Drop-one | Does each baseline variable earn its place? | BVAR(4) | group A sample | as group A |
| Estimator check | Do the chosen variables forecast under the structural package's prior? | bsvars against BVAR | group A sample | as group A |

Every part runs once with CPI-trim as the scored series and once with total
CPI.

## The rule, fixed before the first run

1. **Round 1.** The six-variable baseline (the September model with the
   scored inflation series in the inflation slot) plus each testable series
   added as a seventh variable, including the other inflation series.
2. **Advance.** A candidate advances if, on the *selection folds*, its RMSFE
   ratio to no-change is below the baseline's at **every** horizon from 4 to
   8. Of those, the best three by the mean ratio over horizons 4 to 8 go to
   round 2.
3. **Round 2.** Each advancing variant plus one more group-A candidate.
   Duplicate variable sets run once.
4. **Pick.** The add variant with the lowest mean ratio over horizons 4 to 8
   on the selection folds, across both rounds, that also beats the baseline
   on the *confirmation folds*. If no variant clears both, the baseline
   stands. Drop-one variants are diagnostics of the current slots, not
   candidates.
5. **Reported but never used to choose:** horizons 1 to 3, the mean over
   horizons 4 to 12, the AR(4) benchmark.

**Selection folds** are origins up to 2019Q4; **confirmation folds** are
origins from 2020Q1 to the last origin the horizon allows (2023Q1 with
12-quarter outcomes). The confirmation outcomes cover the 2021-23 surge and
the disinflation. That is a hard test and it is meant to be.

## Why these rules

- **No-change, not AR(4).** September found the AR(4) on a 40-quarter window
  weak at long horizons, so ratios to it flatter every model. At horizons 4
  and 8 the seasonal random walk is the last observation, the forecast the
  Bank's own fan charts are judged against.
- **Horizons 4 to 8 decide.** The projection is years out, and short-horizon
  skill is mostly persistence that every variant has. The challenge asks for
  three years, so horizons run to 12 and the 4-to-12 mean is reported, but
  the pre-registered score stays at 4 to 8 so results are comparable with the
  first runs of the day.
- **Every horizon, not the mean.** With about 40 candidates and a 5%
  significance line, two or three would beat the baseline by luck on one
  horizon. Requiring all five is a cheap multiple-comparison guard.
- **Hold out the confirmation folds.** The selection rule is applied to many
  variants, so the best one's selection score is biased up. Its score on
  folds that never entered the selection is the number to believe.
- **Greedy.** Interactions between candidates are possible but we have no
  power to detect them on this many folds. Round 2 catches the first-order
  ones.
- **Two targets.** The participant guidelines ask for "CPI inflation" over
  three years and the inflation target is 2% on total CPI; the Bank reads
  CPI-trim for underlying inflation and the September model was built as
  its reaction function. Both are run so the notebook can say which
  variables are forecast variables and which are story variables.
- **Every testable series, not a screened subset.** An earlier version of
  this day's search tested only the ten series the EDA screen favoured. The
  screen judges each series alone against one target and the model is a
  system, so the search now tests every series with enough history and the
  screen is documentation only.

## Data

Everything in the September file holds (latest vintages, quarterly means,
units, splices, no differencing of unit-root series). In addition:

- **Group A (29 series, 1998Q1-2026Q1):** the output-gap alternatives, GDP
  growth and monthly GDP, new housing prices (y/y), EI beneficiaries (y/y),
  both inflation-expectations series (levels), FAM-IO, GRACE, US real GDP,
  Brent and BCPI energy (100 × log levels), the labour force and
  manufacturing employment (100 × log levels), GSCPI (level, zero-mean),
  SEPH, LFS-Micro and LFS wage growth (y/y), both unit labour costs (y/y),
  the IPPI (y/y), population growth (y/y), the long-term unemployed share,
  Ontario and Quebec unemployment, the prime-age employment rate, the
  participation rate, and the BOS labour-shortage share.
- **Group B (8 series, 2001Q1-2026Q1):** the 2-, 5-, 10-year and long GoC
  benchmark yields, the 1-3 year and over-10-year marketable yields, the
  nominal CEER, and BOS shortage intensity.
- **Not testable:** job vacancies, the condo price index and the BOS hiring
  balance (2015-17), the real-time MPR gap (2011), the LMI (2003),
  wage-common (stopped 2024), the OECD producer-price series on FRED (stale).
- **Prior own-lag means:** zero for the inflation series, gaps, GDP growth,
  unemployment rates, shares, balances, the expectations series and every
  y/y growth rate; random walk for the yields and log levels.
- US GDP needs `FRED_API_KEY` (environment or `.env`).

## Model

- **BVAR(4), reduced form, for the search.** It forecast best in the
  September model ablation and needs no causal ordering, so a candidate can
  be added without deciding where it sits. Minnesota prior with the package
  defaults; prior scale from an AR(p) residual standard deviation. 1000 draws
  after 500 burn-in per fold, seed fixed, posterior median.
- **The structural model is the same model plus a recursive ordering**
  (world prices, activity, labour, inflation, expectations, policy rate,
  exchange rate). The ordering changes impulse responses, not forecasts, so
  the forecasting side is where the variable choice is tested.
- **Estimator check.** The chosen seven variables are also run under the
  `bsvars` package's structural prior (standardised inside the window,
  default hyperpriors, same draws) on the same sample, so the notebook can
  say what the choice of prior costs in forecast accuracy.
- **Seven or eight variables on a 40-quarter window** means 29 to 33
  coefficients per equation on 36 observations. The prior does almost all
  the work; a candidate can fail simply because the window is too short to
  learn its coefficients. **(untested: a 60-quarter window would halve the
  folds)**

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
  confirmation check under the trim target. The rule now says so.
- An earlier version of the day's work also ran a 36-cell structural grid
  (activity measure, lags, foreign block, expectations) in `bsvars`. Its one
  finding that survived scrutiny, that the structural package's prior
  forecasts far worse than the Minnesota prior on these windows, is kept as
  the estimator check; the rest of the grid was within noise and is dropped
  from the notebook. The grid's cells and its first-pick knife edge (a cell
  that failed confirmation by one thousandth) are in the git history.

## Findings (3 October 2026, data as published that day)

Scores are RMSFE ratios to no-change, mean over horizons 4 to 8; group A
sample 1998Q1-2026Q1, 49 selection folds and 13 confirmation folds.

| Scored on | Model | Selection | Confirmation | Confirmation, h4-12 |
|---|---|---|---|---|
| CPI-trim | September six | 0.806 | 1.214 | 1.496 |
| CPI-trim | Pick: + Consensus expectations, integrated gap in the activity slot | 0.766 | 1.118 | 1.296 |
| CPI-trim | the seven under the bsvars prior | 0.862 | 1.940 | 3.024 |
| Total CPI | September six | 0.805 | 0.919 | 0.965 |
| Total CPI | Pick: + Ontario unemployment + BOS labour shortages | 0.755 | 0.900 | 0.936 |
| Total CPI | the seven (six + expectations) under the bsvars prior | 0.773 | 1.296 | 1.818 |

- **Of 37 testable series, one clears both fold sets per target.** Consensus
  expectations for CPI-trim (every round-2 pair that clears both contains
  it; the best swaps in the integrated gap). Ontario's unemployment rate for
  total CPI (best pair adds the BOS labour-shortage share). Nothing else,
  including every wage measure, both unit labour costs, producer prices,
  population, GSCPI and the yields, helps on both fold sets for either
  target. Group B adds nothing for trim; for total CPI, BOS shortage
  intensity clears selection and ties the baseline on confirmation.
- **The gains are small.** 5% / 8% for the trim pick before / after 2020;
  6% / 2% for the headline pick. No Diebold-Mariano test would reject equal
  accuracy on 13 folds.
- **Every baseline variable earns its place.** Removing any worsens the
  confirmation score under both targets; the policy rate most (trim
  selection score above 1 without it). Removing BCPI improves the pre-2020
  score under both targets and is the worst change for trim after 2020
  (1.346): the clearest case for holding out the confirmation folds.
- **The prior matters more than any variable.** The same seven variables
  forecast far worse after 2020 under the bsvars prior than under the
  Minnesota prior, and at three years by about a factor of two. The
  structural model should be the Minnesota-prior fit with the recursive
  ordering applied; bsvars is a cross-check on the shock responses.
- **Headline beats no-change after 2020; trim does not.** Energy is a
  forecastable part of headline through commodity prices and the exchange
  rate.
- **Recommended single specification:** the six plus Consensus expectations
  with the integrated gap, four lags, Minnesota prior, recursive ordering
  (BCPI, gap, unemployment, inflation, expectations, policy rate, USD/CAD),
  with the inflation column set to the series being forecast. The headline
  pick is the documented alternative.

## Things assumed away

- No real-time vintages (the real-time MPR gap starts in 2011 and was not
  used). No MPR benchmark. No model combination. No search over prior
  tightness, lag length or window length alongside the variables. No
  interaction beyond pairs. No other confirmation split was tried.
