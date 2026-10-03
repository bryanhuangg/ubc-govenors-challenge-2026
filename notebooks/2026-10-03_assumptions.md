# Assumptions behind the October 2026 variable search, the bsvars grid and the headline re-run

Covers the three notebooks below and nothing else. The September assumptions
file still governs the three September notebooks; everything below that is
not restated there is new.

| Notebook | Question | Model | Sample | Folds |
|---|---|---|---|---|
| `2026-10-03_variable_search.ipynb` | Which tracker variables earn a slot in the forecasting model? | BVAR(4) | common sample, 1998Q1-2026Q1 | 66 |
| `2026-10-03_bsvar_grid.ipynb` | In the structural estimator, which activity measure, lag length and foreign-block treatment, with or without expectations? | bsvars, plus four BVAR(4) comparisons | common sample, 1997Q1-2026Q1 | 70 |
| `2026-10-03_headline_target.ipynb` | Do the same variables and settings win when total CPI is the scored target? | BVAR(4) search, then the bsvars grid | 1996Q2-2026Q1 (search), 1997Q1-2026Q1 (grid), horizons to 12 | 66 / 62 |

## The rule, fixed before the first run

The search is greedy and bounded, not exhaustive. With 10 candidates there
are over a thousand subsets; we run about 45 variants.

1. **Round 1.** The six-variable baseline; the baseline with each variable
   dropped (five variants, the target cannot be dropped); the two
   alternative output gaps swapped into the activity slot; and each of the
   eight other candidates added as a seventh variable.
2. **Advance.** A swap or add-one variant advances if, on the *selection
   folds*, its RMSFE ratio to no-change is below the baseline's at **every**
   horizon from 4 to 8. Of those, the best three by the mean ratio over
   horizons 4 to 8 go to round 2.
3. **Round 2.** Each advancing variant plus one more candidate (an add, or a
   gap swap if the gap is still the baseline's). Duplicate variable sets are
   run once.
4. **Pick.** The winner is the swap or add variant with the lowest mean
   ratio over horizons 4 to 8 on the selection folds, across both rounds.
   Drop-one variants are diagnostics of the current slots, not candidates:
   the question is which tracker variables to add, and a smaller model that
   scores well on one fold set is reported, not picked. (The first draft of
   this rule did not say so and the notebook's code took the global minimum,
   which was a drop-one variant; both readings are reported in the notebook
   and the drop-one variant fails the confirmation folds anyway.) It is then
   compared with the baseline on the *confirmation folds*, which the
   selection never saw. If it does not beat the baseline there, the honest
   answer is that the search found nothing robust, and the baseline stands.
5. **Reported but not used to choose:** horizons 1 to 3, the AR(4)
   benchmark, Diebold-Mariano p-values.

**Selection folds** are origins up to 2019Q4 (pre-pandemic outcomes to
2021Q4); **confirmation folds** are origins 2020Q1 to 2024Q1, whose outcomes
cover the 2021-23 surge and the disinflation. That is a hard confirmation
set and it is meant to be.

## Why these rules

- **No-change, not AR(4).** The September notebooks found the AR(4) on a
  40-quarter window weak at long horizons, so ratios to it flatter every
  model. At horizons 4 and 8 the seasonal random walk is the last
  observation, the forecast the Bank's own fan charts are judged against.
- **Horizons 4 to 8.** The Governor's Challenge projection is two years out.
  Short-horizon skill is mostly persistence and every variant has it.
- **Every horizon, not the mean.** With about 45 variants and a 5%
  significance line, two or three would beat the baseline by luck on one
  horizon. Requiring all five is a cheap multiple-comparison guard.
- **Hold out the confirmation folds.** The selection rule is applied to many
  variants, so the best one's selection-fold score is biased up. Its score
  on folds that never entered the selection is the number to believe.
- **Greedy.** Interaction effects between candidates are possible but we
  have no power to detect them on 66 folds. Round 2 catches the first-order
  ones.

## Data

Everything in the September file holds (latest vintages, quarterly means,
units, splices, no differencing of unit-root series). In addition:

- **Common sample 1998Q1-2026Q1** (113 quarters), set by EI beneficiaries,
  whose y/y growth starts in 1998. Every variant, the baseline included, is
  scored on the same 66 origins (2007Q4-2024Q1; 49 selection, 17 confirmation), so the September numbers for
  the baseline (1996Q2 sample, 73 folds) are not comparable in level.
  **(matters: the September file showed sample changes move every number)**
- **Candidates** are the top two tiers of the 2026-10-03 EDA ranking
  (`reports/eda/2026-10-03_variable_search/ranking.md`) with history to 1998 or earlier:
  integrated and extended-multivariate-filter output gaps (as swaps), new
  housing prices (y/y), EI beneficiaries (y/y), Consensus and bond-implied
  inflation expectations (levels), FAM-IO, US real GDP, labour force and
  manufacturing employment (100 × log levels).
- **Left out, and why.** Job vacancies, the condo price index and the BOS
  future-employment balance start in 2015-17: too short for a 40-quarter
  window. The OECD producer-price series on FRED are stale (2022 and 2023)
  and cannot enter a live forecast. GSCPI, every wage measure, both unit
  labour costs, the IPPI, population and the long yields had no clear pass
  in the screen. Brent and BCPI energy are the commodity-slot swap already
  run in September; the 2- and 10-year yields are the rate-slot swap already
  run there. The LMI starts in 2003 and would cost another five years of
  sample.
- **US GDP** needs `FRED_API_KEY` (environment or `.env`).

## Model

- **BVAR(4), reduced form.** The reduced-form BVAR forecast best in the
  September model ablation and needs no causal ordering, so a new variable
  can be added without deciding where it sits in the structural chain. The
  structural story (bsvars) is fitted once, to the winner, afterwards.
- **Priors.** As in September: the package's Minnesota prior with default
  hyperpriors, prior scale from an AR(p) residual standard deviation, own-lag
  prior mean zero for CPI-trim, the gaps, unemployment, the two expectations
  series and the two y/y growth rates (housing, EI), random walk for the
  levels (BCPI, policy rate, USD/CAD, FAM-IO, US GDP, labour force,
  manufacturing employment).
- **Draws.** 1000 kept after 500 burn-in per fold, seed fixed, posterior
  median as the point forecast.
- **Seven or eight variables on a 40-quarter window.** A seven-variable
  VAR(4) has 29 coefficients per equation on 36 observations; an
  eight-variable one 33. The prior is doing almost all the work, which is
  the point of using a BVAR, but it also means a candidate can fail to help
  simply because the window is too short to learn its coefficients.
  **(untested: a 60-quarter window would halve the number of folds)**

## Backtest

- Walk-forward, 40-quarter window, refit every quarter, no embargo, horizons
  1 to 8, benchmarks no-change and AR(4), as in September.
- Run through `backtesting.quick_run`, which keeps the per-fold errors so the
  selection/confirmation split is made after the fact from the same run.
  Fold errors are cached under `reports/variable_search/<variant>.csv`.
- Variants run in parallel processes (one R subprocess per fold). The
  estimator is seeded, so the parallel run reproduces the serial one.

## What the run showed mattered

- **The confirmation split.** The best selection score across every variant
  belongs to the baseline without BCPI, and it is the worst performer on the
  confirmation folds (ratio 1.36 against the baseline's 1.18, Diebold-Mariano
  p below 0.05 at every horizon). The best *confirmation* scores belong to
  variants with US GDP or new housing prices that are poor on the selection
  folds. Picking on either fold set alone would have told a different story.
- **Prior own-lag means.** EI beneficiaries' y/y growth, with a zero own-lag
  prior mean, produced explosive forecasts after the 2020 spike (confirmation
  ratio 7.6). A candidate whose history contains one outlier regime needs a
  tighter prior or a different transform before it can be judged.
- **Expectations.** Consensus 2-3 year expectations is the only single
  addition that beats the baseline at every scoring horizon on the selection
  folds and it also improves the confirmation folds; the bond-implied measure
  does not. The gain is small (mean ratio 0.79 against 0.81 selection, 1.14
  against 1.18 confirmation) and never significant on a Diebold-Mariano test.

## The bsvars grid, fixed before its first run

Same backtest, same scoring rule, same selection/confirmation split as the
search. The grid has four dimensions and 36 cells, plus two BVAR(4)
comparisons on the same sample:

- **Activity slot:** the integrated output gap (best in the search), quarterly
  GDP growth (annualised q/q), or the log level of monthly real GDP averaged
  within the quarter. The gap updates only with each MPR, so a live forecast
  from it can start no later than the last MPR quarter (2026Q1 today); the
  GDP measures reach 2026Q2 and the monthly one reaches July. This dimension
  asks what the gap's lag costs.
- **Expectations:** with or without Consensus 2-3 year CPI expectations,
  ordered after inflation and before the policy rate (expectations respond to
  inflation within the quarter; the Bank responds to both).
- **Lags:** 2 or 4. September found the Bayesian models insensitive to lag
  length at short horizons; a seven-variable model on 40 quarters may prefer 2.
- **Foreign block:** BCPI endogenous and ordered first (September's setup);
  BCPI exogenous; or BCPI and US real GDP both exogenous. Exogenous series
  enter every equation through their current value and have no equation of
  their own, so world prices and US demand cannot respond to Canadian
  shocks even at lags. **Over the forecast horizon they are held at their last
  value.** That is the no-change assumption, chosen so the backtest stays an
  honest forecast; conditioning on the realised path would be a scenario
  evaluation, not a forecast, and is left for the scenario notebooks.
- **Reference cell:** gap, no expectations, 4 lags, BCPI endogenous, which is
  the September six-variable SBVAR with the integrated gap. Every cell is
  compared with it; the advancement test (beat it at every scoring horizon on
  the selection folds) and the confirmation check are as in the search.
- **Pick rule:** lowest selection score among cells that beat the reference at
  every scoring horizon; confirmed on the held-out folds. If no cell clears
  both, the reference stands. The gap-free cells are reported separately as
  the candidates for the live forecast, because the gap cells cannot forecast
  from the latest quarter.
- **Sample 1997Q1-2026Q1** (117 quarters, 70 origins, 2006Q4-2024Q1; 53
  selection, 17 confirmation), set by monthly GDP, which starts in 1997.
- **bsvars settings** as in September: standardised inside the window, default
  hyperpriors, 1000 draws after 500 burn-in, posterior median, seed fixed.
  Monthly GDP and US GDP are log levels with the random-walk own-lag prior.

## What the grid showed mattered

- **The estimator, above everything in the grid.** Every bsvars cell scores
  1.25 to 3.1 on the confirmation folds against 1.11 to 1.33 for the BVAR(4)
  comparisons, and the best bsvars selection score (0.857) trails every BVAR
  cell (0.78 to 0.80). bsvars for structure, BVAR for forecasts, as in
  September but with the gap measured.
- **Expectations** help in every estimator and on both fold sets (bsvars
  marginal means 1.12 to 0.98 selection, 2.22 to 1.75 confirmation).
- **Four lags beat two** on average in bsvars; the foreign-block treatment has
  no consistent winner (endogenous better before 2020, exogenous after).
- **The pick rule's first candidate failed confirmation by 0.001** (integrated
  gap with expectations, 4 lags: 1.956 against the reference's 1.955), and
  the pick fell to the next advancing cell, quarterly GDP growth with
  expectations, 2 lags, BCPI and US GDP exogenous (0.859 / 1.418). That cell
  is gap-free, so it can forecast from 2026Q2.
- **The gap's lag in the forecasting model** costs about 3% on the
  confirmation folds when monthly GDP replaces it (BVAR 1.146 against 1.109)
  and improves horizons 1 to 3; quarterly GDP growth in the BVAR is best on
  selection (0.781) and worst on confirmation (1.333).

## The headline-CPI re-run, fixed before its first run

The search and the grid above scored CPI-trim because the September model
was built as the Bank's reaction-function model and trim is what the Bank
reads for underlying inflation. The participant guidelines ask for "CPI
inflation" over three years, the inflation target is 2% on total CPI, and
the MPR projection we will be compared with is a headline projection. So
both exercises are re-run with **total CPI as the scored column**. The
change of target is recorded here before the first run so it reads as a
decision, not as a search for a better-looking number.

Covered by `2026-10-03_headline_target.ipynb`.

- **Target:** `CPI_TOTAL` (Valet `STATIC_TOTALCPICHANGE`, y/y %), first
  column of every spec, zero own-lag prior mean like trim.
- **Baseline:** the September six with total CPI in the inflation slot.
  **CPI-trim becomes a candidate** like any other, added as a seventh
  variable in round 1, so the search says whether underlying inflation
  earns a slot in a headline model rather than assuming it.
- **Candidates:** the search's list plus CPI-trim, minus EI beneficiaries,
  which produced explosive paths under the zero own-lag prior in the trim
  search and needs a different transform before it can be judged. Dropping
  it moves the common sample to 1996Q2-2026Q1 (120 quarters).
- **Horizons 1 to 12**, to cover the challenge's three-year projection. The
  **scoring rule is unchanged** (mean ratio over horizons 4 to 8, selection
  folds to 2019Q4, beat the baseline at every scoring horizon to advance,
  confirm on the held-out folds) so the headline results are comparable
  with the trim results. The mean over horizons 4 to 12 is reported beside
  it, not used to choose. With 12-quarter outcomes the last origin is
  2023Q1, so the confirmation set has 13 folds rather than 17.
- **Grid:** the same 36 cells and four BVAR comparisons, scored on total
  CPI. The inflation block of the structural ordering is trim then total if
  `add_CPI_TRIM` passes the advancement test in round 1 (underlying
  inflation first, the noisier headline responding to it within the
  quarter), and total alone otherwise. Everything else as in the trim grid.
  The grid's common sample is 1997Q1-2026Q1 because of monthly GDP.
- **Reading rule.** The question is whether the same variables win under
  both targets. If they do, the September choice of target cost nothing. If
  they differ, the variables that help only headline (energy, the exchange
  rate, the foreign block) are forecast variables and the ones that help
  only trim are story variables, and the presentation should say which is
  which.
- **Comparison in percentage points is not meaningful** across targets:
  headline is about twice as noisy as trim, so its errors in pp are about
  double for any model. Only ratios to each series' own no-change forecast
  are compared.

## What the headline re-run showed mattered

- **Structure carries over, the addition does not.** Under total CPI the
  estimator ranking, the gap's robustness, the GDP-growth trap and the lag
  result all repeat. Consensus expectations is neutral for headline (BVAR
  0.831 / 0.912 with, 0.825 / 0.926 without) and CPI-trim hurts a headline
  model as a seventh variable (0.859 / 1.055 against 0.821 / 0.919). No
  search variant cleared both tests, so the September six is the headline
  model.
- **Headline beats no-change after 2020; trim did not.** BVAR confirmation
  ratios 0.91 to 1.02 at horizons 4 to 8 and about 0.95 to 0.99 at 4 to 12.
- **Three-year horizons sink bsvars.** Confirmation ratios over horizons 4
  to 12 of 1.5 to 10 against 0.98 to 0.99 for the BVAR gap cells.
- **Dropping BCPI no longer collapses on headline** (0.925 against 0.919),
  because headline's own lags carry the energy price. It stays for the
  structural story and the scenarios.

## Things assumed away

- No real-time vintages (the real-time MPR gap starts in 2011 and was not
  used). No MPR benchmark. No model combination. No search over lag length
  or prior tightness alongside the variables. No interaction beyond pairs.
