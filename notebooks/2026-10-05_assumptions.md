# Assumptions behind the October 2026 final SBVAR ablation

Covers `2026-10-05_sbvar_ordering_ablation.ipynb` only. Everything not listed
here is as in `2026-09-26_assumptions.md` (latest vintages, quarterly
averages, the two splices, bsvars with its hierarchical Minnesota prior,
in-window standardisation, posterior-median forecasts, fixed seeds, the
40-quarter walk-forward). This file records only what differs.

| Notebook | Question | Model | Sample | Folds |
|---|---|---|---|---|
| `2026-10-05_sbvar_ordering_ablation.ipynb` | Order 1 vs order 2, and order 1 with consensus inflation expectations added | bsvars, 4 lags | 1996Q2-2026Q2 | 74 |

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
