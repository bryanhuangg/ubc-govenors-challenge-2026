# Assumptions behind the October 2026 SBVAR ablations

Covers `2026-10-05_sbvar_ordering_ablation.ipynb`, `2026-10-05_sbvar_lag_ablation.ipynb` and
`2026-10-05_sbvar_covid_dummies.ipynb` and `2026-10-05_sbvar_final_model.ipynb`. Everything not listed
here is as in `2026-09-26_assumptions.md` (latest vintages, quarterly
averages, the two splices, bsvars with its hierarchical Minnesota prior,
in-window standardisation, posterior-median forecasts, fixed seeds, the
40-quarter walk-forward). This file records only what differs.

| Notebook | Question | Model | Sample | Folds |
|---|---|---|---|---|
| `2026-10-05_sbvar_ordering_ablation.ipynb` | Order 1 vs order 2, and order 1 with consensus inflation expectations added | bsvars, 4 lags | 1996Q2-2026Q2 | 74 |
| `2026-10-05_sbvar_lag_ablation.ipynb` | Order 2 at 1, 2, 3, 4, 6 and 8 lags: forecast path, shock responses, backtest, and against the MPR | bsvars | 1996Q2-2026Q2 | 74 |
| `2026-10-05_sbvar_covid_dummies.ipynb` | Order 2, 4 lags, with and without pulse dummies for 2020Q2 and 2020Q3 | bsvars | 1996Q2-2026Q2 | 74 |
| `2026-10-05_sbvar_final_model.ipynb` | The final model: order 2, 4 lags, BCPI as a growth rate, against the BCPI-level version | bsvars | 1996Q2-2026Q2 | 74 |

## What changed from September

- **Target is total CPI**, not CPI-trim, in every variant and in the
  backtest. Scores are therefore not comparable in pp with the CPI-trim rows
  of the September notebooks; compare by the ratio to no-change.
- **Activity is real GDP growth** (q/q annualised, StatCan `v62305752`), not
  the output gap. The 26 September swap found GDP growth forecast CPI-trim
  worse beyond two quarters; it is used here because the team chose it, not
  because it won.
- **Two orderings**, differing only in where USD/CAD sits:
  - Order 1: BCPI, USD/CAD, GDP growth, unemployment, CPI total, policy rate.
  - Order 2: BCPI, GDP growth, unemployment, CPI total, policy rate, USD/CAD.
  The ordering is a contemporaneous (Cholesky) restriction only. It
  just-identifies the model, so with least squares it would not change the
  forecast. In bsvars it does, through the prior on the structural matrices,
  and the run showed the effect is large at long horizons. **(matters)**
- **Inflation expectations** are tested only as an add-on to order 1, as a
  seventh variable ordered last (so it responds to every shock within the
  quarter and nothing responds to it within the quarter). The measure is
  `INFEXP_CONSENSUS`, Valet `INDINF_EXPECTTWOTHREE_Q`, the consensus CPI
  forecast 2 to 3 years ahead. Rounded to 0.1 and almost flat at 2.0, so its
  within-window standard deviation is about 0.05 pp and standardisation
  mostly amplifies rounding. Own-lag prior mean zero. Placing it last was a
  choice, not tested; survey expectations are slow, so the timing story
  would put them early.
- **The bond-implied measure** (`INFEXP_BOND`, Valet `INDINF_INFEXP_BOND_Q`)
  is registered in `helpers/panel.py` and was tried in a first run with both
  orders. It made horizons 1 to 3 4 to 6% worse and sent the policy-rate
  path to 5.1% by 2028Q2, so it was dropped from the notebook.
- **Common sample** is the window where all seven series exist, 1996Q2
  onward, set by the policy-rate splice; the expectations series does not
  shorten it.
- **Impulse-response scaling** adds a USD/CAD shock scaled to +10% (a 10%
  CAD depreciation) beside the +100 bp policy and +10% commodity shocks.

## Findings

- **Order 2, no expectations is the pick.** The story chooses it and the
  data agree: a +100 bp policy surprise appreciates the CAD 3.9% on impact.
  Order 1 instead finds the Bank cutting 0.16 pp after a 10% depreciation,
  the wrong sign for an inflation targeter. Order 2 roughly doubles CPI
  total's response to policy (-0.47 pp peak against -0.26), because the
  exchange-rate channel is credited to policy rather than to FX shocks.
- **Ordering moves bsvars' forecasts.** The two orders are within 3% of each
  other at horizons 1 to 3, but order 2 is 7% worse at 4 quarters and 29%
  worse at 8 (4.23 against 3.28 pp). From 4 quarters on no variant is
  significantly better than no-change, and beyond 5 every variant is worse
  than the AR(4). There is no pairwise test between variants, so the gap is
  unproven.
- **Consensus expectations stay out of the core model.** Added to order 1,
  they make horizons 2 to 5 5 to 16% worse than order 1 alone and help only
  at 7 and 8 quarters (2% and 8%), where every model already loses to the
  AR(4). They flatten the policy path near 2.2 to 2.5% and barely respond to
  shocks (at most 0.03 pp), consistent with anchored expectations.
- **Skill.** All three beat no-change at 1 to 3 quarters (DM p at or below
  0.02, except the consensus variant at 3 quarters, 0.12). The no-change
  benchmark is the seasonal random walk, which flatters every model at 1
  quarter.

## The lag ablation

Same model as the ordering notebook's pick (order 2, no expectations); only
the lag length changes. Two additions:

- **The July 2026 MPR path** (Valet `MPR_2026M07_SQP_CAN_CPI_YOY`) is drawn
  next to each forecast. It is the Bank's projection, conditioned on its own
  policy path and judgment; ours is unconditional.
- **Comparison against the Bank at its own dates.** For each of the 12 MPRs
  since July 2023 with a quarterly CPI table (April 2025 has none), each lag
  length is refitted on the 40 quarters up to the last complete quarter
  before publication. Both are scored on the quarters the Bank projected that
  have since been observed. The Bank publishes mid-quarter with one or two
  months of the current quarter's CPI, so the current-quarter row favours it.
  Latest-vintage CPI is used as the outturn; CPI is barely revised. 25 pairs
  from 2023-26, overlapping, so no test is run.

### Findings

- **No lag length gives a moderate path.** All start at 3.3-3.5% in 2026Q3
  (Bank 2.5%) and peak at 4.1-5.0%. The gap is in the starting point and the
  missing anchor, not the dynamics. Four lags is the most extreme path; six
  and eight end 2028 at 3.4% and 3.0%. **(matters)**
- **The story is robust to the lag length.** For 2 to 8 lags a +100 bp shock
  lowers CPI total 0.41-0.49 pp at peak and strengthens the CAD 3.1-5.9% on
  impact. One lag gives 0.25 pp and 2.2%.
- **Near versus far horizons.** 1 to 4 lags tie at 1 to 3 quarters and all
  beat no-change significantly; 6 and 8 lags are 7-12% worse there. From 6
  quarters out 8 lags is best and 4 lags worst (2.50 against 4.23 pp at 8).
  Four lags does not minimise RMSE on this model.
- **Against the Bank** six and eight lags halve the gap from 3 quarters out,
  but the Bank is better at every horizon.

## The pandemic dummies

- **Which quarters.** 2020Q2 and 2020Q3 only, chosen on the data before any
  result was seen: real GDP growth of -37% and +42% annualised, more than 15
  standard deviations from its spread outside 2020 (2.5 pp), with
  unemployment jumping to 13.5%. 2020Q1 (-7.6%) and 2020Q4 (+7.7%) are within
  about three and stay in. Not tested: other sets of quarters.
- **How.** One pulse dummy per quarter, passed to bsvars as an exogenous
  variable (`bsvars.fit(..., dummies=...)`) and set to zero in the forecast.
  The dummies get bsvars' default prior for exogenous terms; they are not
  standardised. A dummy outside the window, or among its first `lags` rows,
  is dropped. Lenza and Primiceri (2022) instead scale the residual variance
  in the pandemic quarters; dummies are the simpler version of the same idea
  and were not compared with it.
- **Where it bites.** Only windows containing 2020Q2: 16 of the 74 backtest
  folds, every one of the 12 MPR comparisons, and the full-sample fit.

### Findings

- **Not adopted.** The dummies bring the 2028Q4 forecast to 2.0% (4.2%
  without) but move the next five quarters further from the Bank, and make
  the backtest 3-22% worse from four quarters out (5.18 against 4.23 pp at
  eight), driven by the 16 folds that forecast the 2021-23 surge.
  **(matters)**
- **The story is robust to them.** +100 bp lowers CPI total 0.55 pp at peak
  (0.47 without); the CAD strengthens 3.8% on impact (3.9%).
- **Against the Bank** they help only five or more quarters out (1.37 against
  1.62 pp); the Bank stays better at every horizon.

## The final model: BCPI as a growth rate, eight lags

- **The change.** BCPI enters as `BCPI_GROWTH`, the annualised
  quarter-on-quarter percent change of its quarterly average (the `saar`
  transform, as for GDP growth), with an own-lag prior mean of zero, and the
  model has eight lags. Everything else is the ordering notebook's pick:
  order 2, no expectations, no dummies. The notebook also shows BCPI growth
  at four lags and the previous model (BCPI level, four lags) so each change
  can be read separately. **(matters)**
- **Why growth, stated before the backtest.** BCPI rose about 23% in the year
  to 2026Q2. In levels, with CPI entering as a y/y rate, the model read a high
  commodity price as inflationary for as long as it stayed high: holding BCPI
  flat at its 2026Q2 level still kept the CPI forecast above 4% in a scratch
  conditional forecast. Commodity-price growth is the natural match for an
  inflation rate. This settles the September levels-versus-differences
  question for BCPI.
- **Why eight lags.** Chosen by the team after the level model's lag ablation
  showed eight lags best five to eight quarters out and against the Bank's
  longer projections. With eight lags each equation has 49 coefficients on
  32 usable observations per backtest window, so it leans on the prior.
- **USD/CAD stays in levels.** Entering it as growth too gave a policy-rate
  path falling to 0.5% by 2028 in a scratch run; not taken further.
- **Commodity shock sizing.** In the growth models the shock is scaled so that
  the BCPI level rises 10% on impact (an annualised growth shock of 40), and
  the level response is the cumulated growth response divided by four.

### Findings

- **Path.** CPI total 3.1% in 2026Q3 falling to 2.6% from 2027Q4 (previous
  model: 4.9%); the July MPR path sits inside the 68% band. Policy rate flat
  at 2.3-2.4% (previous: 5.4% by 2028Q4).
- **Backtest.** 8-19% worse than the previous model one to three quarters
  out, losing significance against no-change at three (DM p 0.28); 16-53%
  better from five quarters (2.00 against 4.23 pp at eight), the only version
  below no-change there (not significantly).
- **Against the Bank.** Matches it three to four quarters out (0.41 against
  0.42 pp); 0.54 against 0.21 at five or more; no better than the previous
  model nearer in.
- **Story.** +100 bp lowers CPI total 0.37 pp at peak, CAD +4.9% on impact.
  A 10% commodity-price level shock raises CPI up to 0.33 pp after three
  quarters. The impact dip (-0.31 pp) remains unexplained.
