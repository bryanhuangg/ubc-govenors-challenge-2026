# Assumptions behind the October 2026 SBVAR notebooks

Covers the final model and the four notebooks that support its choices.
Everything not listed here is as in `2026-09-26_assumptions.md` (latest
vintages, quarterly averages, the two splices, bsvars with its hierarchical
Minnesota prior, in-window standardisation, posterior-median forecasts, fixed
seeds, the 40-quarter walk-forward). This file records only what differs.

| Notebook | Role | Sample | Folds |
|---|---|---|---|
| `2026-10-06_sbvar_final_model.ipynb` | **The model**: forecast, shock responses, accuracy against no-change, AR(4) and the Bank | 1996Q2-2026Q2 | 74 |
| `2026-10-05_sbvar_bcpi_growth.ipynb` | Supports BCPI as a growth rate (against BCPI in levels, both at eight lags) | 1996Q2-2026Q2 | 74 |
| `2026-10-05_sbvar_ordering_ablation.ipynb` | Supports order 2 and leaving expectations out | 1996Q2-2026Q2 | 74 |
| `2026-10-05_sbvar_lag_ablation.ipynb` | Supports eight lags (1, 2, 3, 4, 6, 8) | 1996Q2-2026Q2 | 74 |
| `2026-10-05_sbvar_covid_dummies.ipynb` | Supports keeping 2020 in the sample | 1996Q2-2026Q2 | 74 |

Each supporting notebook varies one choice of the final model and holds the
rest fixed.

## The final model

- **Variables, slow to fast (order 2):** BCPI growth, real GDP growth,
  unemployment, CPI total, policy rate, USD/CAD. **Eight lags.** Own-lag prior
  mean zero for BCPI growth, GDP growth, unemployment and CPI total; random
  walk for the policy rate and USD/CAD. No expectations, no dummies.
- **Target is total CPI**, not CPI-trim. Scores are therefore not comparable
  in pp with the CPI-trim rows of the September notebooks.
- **Activity is real GDP growth** (q/q annualised, StatCan `v62305752`), not
  the output gap. The 26 September swap found GDP growth forecast CPI-trim
  worse beyond two quarters; it is used because the team chose it.
- **BCPI as a growth rate** (`BCPI_GROWTH`: annualised quarter-on-quarter
  percent change of the quarterly-average index, the `saar` transform as for
  GDP growth). Why, stated before the backtest: BCPI rose about 23% in the
  year to 2026Q2, and in levels, with CPI entering as a y/y rate, the model
  read a high commodity price as inflationary for as long as it stayed high;
  holding BCPI flat at its 2026Q2 level still kept the CPI forecast above 4%
  in a scratch conditional forecast. Commodity-price growth is the natural
  match for an inflation rate. This settles the September
  levels-versus-differences question for BCPI. **(matters)**
- **USD/CAD stays in levels.** As growth too it gave a policy-rate path falling
  to 0.5% by 2028 in a scratch run (four lags); not taken further.
- **Eight lags** were chosen by the team after the BCPI-level lag ablation
  showed eight lags best five to eight quarters out. With eight lags each
  equation has 49 coefficients on 32 usable observations per backtest window,
  so the estimates lean heavily on the prior. **(matters)**
- **Order 2** (USD/CAD last) is chosen on the story: the exchange rate
  reprices within the quarter to everything, the Bank included. The ordering
  is a contemporaneous (Cholesky) restriction only. In bsvars, which samples
  the lower-triangular structural matrix directly, it also enters the prior,
  so it can move forecasts; on the final model it barely does.

## Shared conventions

- **Impulse responses** are scaled to +100 bp (policy), +10% (USD/CAD, a CAD
  depreciation) and a commodity shock raising the BCPI *level* 10% on impact
  (an annualised growth shock of 40, since one quarter of growth g moves the
  level by about g/4; the level path is the cumulated growth response / 4).
- **The July 2026 MPR path** (Valet `MPR_2026M07_SQP_CAN_CPI_YOY`) is drawn next
  to each forecast. It is conditioned on the Bank's own policy path and
  judgment; ours is unconditional.
- **Comparison against the Bank at its own dates.** For each of the 12 MPRs
  since July 2023 with a quarterly CPI table (April 2025 has none), each model
  is refitted on the 40 quarters up to the last complete quarter before
  publication and both are scored on the quarters the Bank projected that have
  since been observed. The Bank publishes mid-quarter with one or two months of
  the current quarter's CPI, so the current-quarter row favours it.
  Latest-vintage CPI is the outturn. 25 pairs from 2023-26, overlapping, so no
  test is run.
- **No-change means the latest observation.** The final model's notebook
  runs its own walk-forward on the backtester's windows and scores against a
  true no-change forecast, with the backtester's Diebold-Mariano test. The
  supporting notebooks use the framework's benchmark, so their ratios only
  rank variants against each other.
- **The framework's no-change benchmark is too easy near term.**
  `random_walk_seasonal` forecasts each quarter with the value four quarters
  earlier, so one to three quarters ahead it uses data from before the
  forecast date; its RMSE is flat at 1.73-1.74 pp for horizons 1 to 4 and
  2.25-2.26 for 5 to 8, which is why every ratio climbs to about 1 at four
  quarters and drops at five. A true no-change forecast (the latest
  observation), computed by hand on the same 74 folds, scores 0.71, 1.14,
  1.46, 1.74, 1.90, 2.06, 2.21 and 2.26 pp at horizons 1 to 8. Against it the
  final model is 5-9% worse one to three quarters out, ties at four and is
  5-11% better from five. The DM p-values in the notebooks are against the
  seasonal benchmark. **(matters)**

## Findings, final model and BCPI growth

The final model's own notebook gives the accuracy against true no-change; the
`bcpi_growth` notebook compares it with BCPI in levels at eight lags.

- **Path.** CPI total 3.1% in 2026Q3 falling to 2.6% from 2027Q4; the July MPR
  path sits inside the 68% band. Policy rate flat at 2.3-2.4%. With BCPI in
  levels CPI total peaks at 4.4% in 2027Q2 and the policy rate rises to 4.3%
  by 2028Q4; its band misses the Bank's 2.0% for 2027Q4.
- **Backtest against BCPI in levels.** Tie one quarter out, 2-6% worse at two
  and three, 2-20% better from four (2.00 against 2.50 pp at eight).
- **Against the Bank.** Matches it three to four quarters out (0.41 against
  0.42 pp; levels 0.63); 0.54 against 0.21 at five or more (levels 0.69);
  levels is closer over the next two quarters (0.46 and 0.95 against 0.56 and
  0.99).
- **Story.** +100 bp lowers CPI total 0.37 pp at peak after seven quarters;
  the CAD strengthens 4.9% on impact. A 10% commodity-price shock raises CPI
  up to 0.33 pp after three quarters. BCPI in levels gives larger responses
  (0.49 pp, 5.9%, and 0.66 pp after eight quarters for commodities): the
  persistent commodity effect that also drives its forecast overshoot.

## Findings, ordering and expectations

- **Order 2 holds.** A +100 bp surprise strengthens the CAD 4.9% on impact;
  order 1 has the Bank cutting 0.26 pp after a 10% depreciation, the wrong
  sign. CPI response to a hike: -0.37 pp (order 2) against -0.27 (order 1).
- **The ordering no longer moves the forecast.** Same path, backtests within
  5% at every horizon (order 1 marginally ahead). The 29% eight-quarter gap
  in the BCPI-level version came from the level specification.
- **The commodity impact dip is an ordering artefact.** CPI falls 0.31 pp in
  the shock quarter in order 2 and rises 0.06 in order 1, although BCPI growth
  is first in both, so it comes from the prior, not the data. Present the
  commodity response from the third quarter on.
- **Consensus expectations stay out.** On order 1 they help 4% and 1% at one
  and two quarters, then hurt 8-34% from three to eight. The measure
  (`INFEXP_CONSENSUS`, Valet `INDINF_EXPECTTWOTHREE_Q`) is rounded to 0.1 and
  almost flat at 2.0, so standardisation mostly amplifies rounding; ordered
  last, a choice not tested. The bond-implied measure (`INFEXP_BOND`) was
  dropped after the first run (worse near term, policy path to 5.1%).

## Findings, lag length

- **Every lag length gives a moderate path** (2.4-3.2% by 2028Q4); only eight
  lags keeps the policy rate flat (others drift to 2.75-4.7%).
- **Story robust:** -0.33 to -0.41 pp for 2-8 lags, CAD +2.1 to +4.9%.
- **Commodity response fragile:** a later rise at two, three and eight lags,
  none at one, four and six.
- **Backtest:** two to four lags best one to three quarters out; six best at
  four to six, eight at seven and eight. Six lags beats the Bank three to four
  quarters out (0.20 against 0.42 pp, four pairs). Eight kept over six for the
  flat policy path and the commodity pass-through.

## Findings, pandemic dummies

- **Which quarters.** 2020Q2 and 2020Q3, chosen on the data before any result:
  real GDP growth of -37% and +42% annualised, more than 15 standard
  deviations from its spread outside 2020 (2.5 pp). One pulse dummy each,
  passed to bsvars as exogenous (`bsvars.fit(..., dummies=...)`), zero in the
  forecast, default prior; a dummy among a window's first `lags` rows is
  dropped. Lenza and Primiceri (2022) scale the residual variance instead;
  not compared. Only windows containing 2020Q2 change: 16 of 74 folds, all 12
  MPR comparisons.
- **Not adopted; nothing changes.** Path within 0.06 pp, story within
  0.02 pp, backtest within 1% near term and 1-3% worse from five quarters,
  worse against the Bank from three quarters.

## The first versions (BCPI level, four lags)

Kept in git history; summarised because the reasoning built on them.

- **Ordering:** the same structural reading (CAD +3.9% after a hike; order 1's
  Bank cuts 0.16 pp after a depreciation), but order 2 forecast 29% worse at
  eight quarters, which is what first showed that bsvars' prior makes the
  ordering matter for forecasts.
- **Lags:** no lag length gave a moderate path (all peaked at 4.1-5.0%); eight
  lags was best five to eight quarters out.
- **Dummies:** pulled the 2028 endpoint from 4.2% to 2.0% but made the backtest
  3-22% worse from four quarters; not adopted.
- **BCPI growth at four lags** fixed the path but showed no commodity
  pass-through to CPI; eight lags restored it.
