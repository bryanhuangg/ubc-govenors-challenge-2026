# Assumptions behind the October 2026 SBVAR notebooks

Covers the final model, the four notebooks that support its choices, the CPI-trim
comparison and the policy-path scenarios.
Everything not listed here is as in `2026-09-26_assumptions.md` (latest
vintages, quarterly averages, the two splices, bsvars with its hierarchical
Minnesota prior, in-window standardisation, posterior-median forecasts, fixed
seeds, the 40-quarter walk-forward). This file records only what differs.

| Notebook | Role | Sample | Folds |
|---|---|---|---|
| `2026-10-06_sbvar_cpi_total.ipynb` | **The model**: forecast, shock analysis, policy scenarios, accuracy against no-change, AR(4) and the Bank | 1996Q2-2026Q2 | 74 |
| `2026-10-05_sbvar_bcpi_growth.ipynb` | Supports BCPI as a growth rate (against BCPI in levels) | 1996Q2-2026Q2 | 74 |
| `2026-10-05_sbvar_ordering_ablation.ipynb` | Supports order 1 and leaving expectations out | 1996Q2-2026Q2 | 74 |
| `2026-10-05_sbvar_lag_ablation.ipynb` | Supports eight lags (1, 2, 3, 4, 6, 8) | 1996Q2-2026Q2 | 74 |
| `2026-10-05_sbvar_covid_dummies.ipynb` | Supports keeping 2020 in the sample | 1996Q2-2026Q2 | 74 |
| `2026-10-06_sbvar_cpi_trim.ipynb` | CPI-trim in place of CPI total: core inflation's path and the policy rate it implies | 1996Q2-2026Q2 | 74 |
| `2026-10-11_sbvar_policy_paths.ipynb` | Hold, hike now, or hold and hike one or two quarters later, imposed on the final model and the CPI-trim model | 1996Q2-2026Q2 | none |

Each supporting notebook varies one choice of the final model and holds the
rest fixed.

**Forecasts are simulated in our own code.** `bsvars::forecast()` (bsvars 4.0,
CRAN and GitHub master) puts each new forecast into the lag-1 slot but leaves
lags 2 to p at their last observed values for the whole horizon, so with more
than one lag every forecast beyond the first quarter is wrong (bsvars issue
#159). `src/models/bsvars_fit.R` now draws the forecasts itself from the same
posterior draws, shifting all lags each quarter; with fixed coefficients this
matches `vars::predict` exactly, and at one lag it agrees with bsvars within
seed noise. Impulse responses use a separate bsvars routine and are unaffected.
All five notebooks were rerun on October 6 with the fix. What changed: the
final model's CPI path is up to 0.2 pp higher in 2026Q4-2028Q3; its backtest is
within noise of before; eight lags lost its claim to the only flat policy-rate
path and to the best accuracy beyond a year (see the lag findings). **(matters)**

## The final model

- **Variables, external to domestic (order 1):** BCPI growth, USD/CAD, real GDP
  growth, unemployment, CPI total, policy rate. **Eight lags.** Own-lag prior
  mean zero for BCPI growth, GDP growth, unemployment and CPI total; random
  walk for USD/CAD and the policy rate. No expectations, no dummies.
- **Order 1** is the team's choice. A variable responds within the quarter only
  to those ordered before it. Commodity prices are set in world markets; the
  CAD, a commodity currency, is treated as driven by the same external forces;
  the domestic economy reacts to both; the Bank reacts to everything. It is not
  a ranking by speed: the CAD moves fast in markets, and placing it second means
  it cannot react to the Bank within the quarter, so the exchange-rate channel
  of policy is largely missing and the policy effect on inflation is a lower
  bound. The ordering is a contemporaneous (Cholesky) restriction only; in
  bsvars, which samples the lower-triangular structural matrix directly, it
  also enters the prior, but on this model it barely moves the forecast.
  **(matters for the shock analysis)**
- **Target is total CPI**, not CPI-trim. Scores are therefore not comparable
  in pp with the CPI-trim rows of the September notebooks.
- **Activity is real GDP growth** (q/q annualised, StatCan `v62305752`), not
  the output gap. The 26 September swap found GDP growth forecast CPI-trim
  worse beyond two quarters; it is used because the team chose it.
- **BCPI as a growth rate** (`BCPI_GROWTH`: annualised quarter-on-quarter
  percent change of the quarterly-average index, the `saar` transform as for
  GDP growth). Why, stated before the backtest: BCPI rose about 23% in the
  year to 2026Q2, and in levels, with CPI entering as a y/y rate, the model
  read a high commodity price as inflationary for as long as it stayed high.
  Commodity-price growth is the natural match for an inflation rate. Over the
  2006-2024 backtest the two tie up to a year out and growth is more accurate
  beyond (11% at eight quarters); it also has the credible path and the better
  2023-26 record against the Bank.
  **(matters)**
- **USD/CAD stays in levels.** As growth too it gave a policy-rate path falling
  to 0.5% by 2028 in a scratch run (order 2, four lags); not taken further.
- **Eight lags.** With eight lags each equation has 49 coefficients on 32
  usable observations per backtest window, so the estimates lean heavily on
  the prior. Four and six lags forecast about as well; eight is kept for its
  match with the Bank three to four quarters out and for continuity.
  **(matters)**

## Shared conventions

- **Shock sizes.** Policy: +25 bp, one usual step for the Bank. Commodity
  prices: a shock raising the BCPI *level* 10% on impact (an annualised growth
  shock of 40, since one quarter of growth g moves the level by about g/4; the
  level path is the cumulated growth response / 4). Exchange rate: a 10% CAD
  depreciation. The full six-shock grid in the final model uses one-standard-
  deviation shocks.
- **Policy scenarios** (final model): a surprise move in 2026Q3 of -50, -25,
  0, +25 or +50 bp, drawn as the baseline forecast plus the median response
  to a policy shock of that size. The model is linear, so cuts mirror hikes.
  Each is a one-off surprise: afterwards the rate follows the Bank's estimated
  reaction, so it drifts back rather than staying at the new level. The key
  shocks are drawn the same way, as the forecast with and without the shock.
- **The July 2026 MPR** (Valet `MPR_2026M07_SQP_CAN_CPI_YOY`, annual
  `MPR_2026M07_AARGG_CAN_CPI_YOY`) appears in the forecast tables, not on the
  charts. It is conditioned on the Bank's own policy path and judgment; ours is
  unconditional.
- **Comparison against the Bank at its own dates.** For each of the 12 MPRs
  since July 2023 with a quarterly CPI table (April 2025 has none), each model
  is refitted on the 40 quarters up to the last complete quarter before
  publication and both are scored on the quarters the Bank projected that have
  since been observed. The Bank publishes mid-quarter with one or two months of
  the current quarter's CPI, so the current-quarter row favours it.
  Latest-vintage CPI is the outturn. 25 pairs from 2023-26, overlapping, so no
  test is run.
- **No-change means the latest observation.** The final model's notebook runs
  its own walk-forward on the backtester's windows and scores against a true
  no-change forecast, with the backtester's Diebold-Mariano test, and checks
  its errors against the framework's run. The supporting notebooks use the
  framework's benchmark, so their ratios only rank variants against each other.
- **The framework's no-change benchmark is too easy near term.**
  `random_walk_seasonal` forecasts each quarter with the value four quarters
  earlier, so one to three quarters ahead it uses data from before the
  forecast date; its RMSE is flat at 1.73-1.74 pp for horizons 1 to 4 and
  2.25-2.26 for 5 to 8, which is why every ratio climbs to about 1 at four
  quarters and drops at five. A true no-change forecast on the same 74 folds
  scores 0.71, 1.14, 1.46, 1.74, 1.90, 2.06, 2.21 and 2.26 pp at horizons 1 to
  8. **(matters)**

## Findings, final model

- **Forecast.** CPI total 3.1% through 2026Q4, easing to 2.7% by 2027Q2 and
  2.6-2.7% through 2028; annual averages 2.8%, 2.7% and 2.6% for 2026-28 against
  the July MPR's 2.5, 2.0 and 2.1, which sits inside the 68% band. GDP growth
  slows from 2.9% to 1.6% by 2027Q2 and recovers to about 2.3%; unemployment
  edges up from 6.6% to 6.9%; the policy rate stays at 2.2-2.4%.
- **Shocks.** +25 bp lowers CPI total 0.07 pp at its peak after six quarters
  (68% band -0.12 to -0.02); its effects on GDP, unemployment and the CAD are
  small with bands including zero. A 10% commodity-price rise raises CPI total
  0.39 pp after three quarters; a 10% weaker CAD raises it 0.30 pp after three
  years, and the Bank's estimated response is a small cut on impact, then a rise
  of 0.34 pp. Of the six one-standard-deviation shocks, commodity prices, the
  exchange rate, policy (for inflation) and inflation read intuitively; the
  activity shock looks dominated by the 2020 swings and the labour-market shock
  does not behave like a demand shock (possibly labour supply). Present the
  first group only.
- **Policy scenarios.** About 0.06 pp of CPI per 25 bp by 2027Q4 (2.58% after
  +50 bp, 2.71% on hold, 2.83% after -50); no move of this size reaches 2%
  within two years.
- **Accuracy against true no-change.** 5-11% worse one to four quarters out
  (DM p 0.50-0.75), 5-19% better from five, significant at seven and eight
  (p 0.03 and 0.02) and nearly so at six (0.08). Against the AR(4): a tie one
  quarter out, better from two to eight quarters, not significantly.
- **Against the Bank.** Matches it three to four quarters out (0.43 against
  0.42 pp); worse elsewhere (0.54, 1.05 and 1.28 against 0.25, 0.38 and 0.21);
  too low on average over the next four quarters and too high beyond.

## Findings, BCPI growth

- **Path.** In levels CPI total climbs to 4.2% by 2027Q2 and the policy rate
  to 3.5% by 2028Q4; with growth CPI eases to 2.6-2.7% and the rate stays at
  2.2-2.4%.
- **Backtest.** Within 2% one to five quarters out; growth 2-11% better from
  six (1.82 against 2.04 pp at eight).
- **Against the Bank.** Growth much closer three to four quarters out (0.43
  against 1.18 pp) and five or more (1.28 against 1.76), a tie one to two out;
  levels closer only in the current quarter, and too high by 1.0-1.5 pp from
  three quarters out.
- **Story.** Same policy effect (0.07 against 0.06 pp); commodity effect 0.39
  pp with growth, 0.31 with levels.

## Findings, ordering and expectations

- **Order 1, the team's choice.** Same forecast as order 2 and 0-2% more
  accurate at every horizon (1.82 against 1.85 pp at eight quarters), within
  noise. Its commodity response has no impact dip (+0.06 pp, then +0.39 after
  three quarters; order 2: -0.31 then +0.33). BCPI growth is first in both
  orders, so order 2's dip comes from the prior, not the data.
- **Order 1's cost.** The CAD cannot react to policy within the quarter: a
  +25 bp shock lowers CPI total 0.07 pp against 0.09 in order 2, where the CAD
  strengthens 1.2% on impact. And order 1's estimate of the Bank's
  within-quarter reaction to a 10% depreciation is a 0.26 pp cut, the wrong
  sign for an inflation targeter, most likely commodity busts attributed to
  exchange-rate shocks. Sign restrictions would let both react within the
  quarter; not tried.
- **Consensus expectations stay out.** On order 1 they help 4% and 3% at one
  and two quarters, then hurt 5-21% from three to eight. The measure
  (`INFEXP_CONSENSUS`, Valet `INDINF_EXPECTTWOTHREE_Q`) is rounded to 0.1 and
  almost flat at 2.0, so standardisation mostly amplifies rounding; ordered
  last, a choice not tested. The bond-implied measure (`INFEXP_BOND`) was
  dropped after the first run (worse near term, policy path to 5.1%).

## Findings, lag length

- **Every lag length gives a moderate path** (2.4-2.6% by 2028Q4); four, six
  and eight lags keep the policy rate flat (2.3-2.5%), one to three drift up to
  about 2.8%.
- **Story robust:** +25 bp lowers CPI total 0.05-0.08 pp at every lag length;
  a 10% commodity rise lifts it 0.25-0.45 pp.
- **Backtest:** two lags best one and two quarters out, four lags at four,
  six lags best from six to eight quarters with four and eight within 1-8%.
  Four and six are significant against the framework benchmark from five
  quarters, eight from seven. Against the Bank eight matches it three to four
  quarters out (0.43 against 0.42 pp; six 0.68) and six is closest five or more
  out (0.97 against 0.21; eight 1.28). Eight is kept; six is the alternative.
- **Withdrawn:** the pre-fix finding that only eight lags gave a flat
  policy-rate path, and that eight was best beyond a year. Both were artefacts
  of the bsvars forecast bug.

## Findings, pandemic dummies

- **Which quarters.** 2020Q2 and 2020Q3, chosen on the data before any result:
  real GDP growth of -37% and +42% annualised, more than 15 standard
  deviations from its spread outside 2020 (2.5 pp). One pulse dummy each,
  passed to bsvars as exogenous (`bsvars.fit(..., dummies=...)`), zero in the
  forecast, default prior; a dummy among a window's first `lags` rows is
  dropped. Lenza and Primiceri (2022) scale the residual variance instead;
  not compared. Only windows containing 2020Q2 change: 16 of 74 folds, all 12
  MPR comparisons.
- **Not adopted; nothing changes.** Path within 0.1 pp, the policy effect
  identical, backtest within 2% at every horizon.

## Findings, CPI-trim

- **Same model, CPI-trim in the CPI slot** (own-lag prior mean zero, eight
  lags, order 1). Not a candidate for the final model; it answers what core
  inflation does and what policy path it implies.
- **Path.** CPI-trim 1.97% in 2026Q2; forecast 1.8-2.0% through 2027Q2, 2.2% by
  2027Q4, 2.4% by 2028Q4 (68% band 1.5-3.3%).
- **Policy rate.** Eases to 2.0% by 2028 in the CPI-trim model, 2.2-2.4% in the
  final model; no hike in either.
- **Responses.** A 10% commodity rise lifts CPI-trim 0.14 pp at its peak,
  a third of CPI total's 0.39; +25 bp lowers it 0.04 pp.
- **Accuracy.** 21-34% worse than CPI-trim's own no-change at every horizon
  (not significant), so its forecast beyond the near term carries little
  weight. **(matters for how the trim path is presented)**

## Findings, policy paths

- **Method.** Conditional forecasts built from monetary-policy shocks only
  (Waggoner and Zha 1999; Leeper and Zha 2003): each quarter's policy shock is
  solved so the policy rate sits exactly on the chosen path, and the shocks'
  median responses are added to the median baseline. No bands. Paths: hold at
  2.25% (the 2026Q2 rate), +25 bp in 2026Q3, 2026Q4 or 2027Q1, each held to 2028Q4.
- **Cost of waiting.** Hiking one quarter later leaves CPI total at most
  0.015 pp higher, two quarters later 0.028 pp; holding throughout 0.06 pp
  (2.73 against 2.68% in 2027Q4). CPI-trim paths are within 0.03 pp of each other.
- **Growth and jobs.** Unemployment within 0.01 pp across paths; GDP growth a
  few hundredths higher after a hike (an insignificant positive response).
- **Modest interventions.** Largest shock needed is 1.35 standard deviations of
  the policy shock; most are under 0.5. **(matters: the scenarios are within
  the range where the estimated model can be trusted)**

## How the specification was reached

Kept in git history; summarised because the reasoning built on them. The
ablations were first run on BCPI in levels at four lags with order 2. There,
order 2 forecast 29% worse than order 1 at eight quarters (the first sign that
bsvars' prior makes the ordering matter), no lag length gave a moderate path
(all peaked at 4.1-5.0%), and the dummies pulled the 2028 endpoint to 2.0% at a
3-22% cost in accuracy. Moving BCPI to growth fixed the path; at four lags it
lost the commodity pass-through to CPI, which eight lags restored. The team
then chose order 1 over order 2. All of these earlier runs used `bsvars::forecast()`, so their
forecast paths and backtests carry the lag bug described at the top; the path
findings in particular (peaks of 4.1-5.0%, the 2.0% endpoint) should not be
cited.
