# Assumptions behind the October 2026 final SBVAR ablation

Covers `2026-10-05_sbvar_final_ablation.ipynb` only. Everything not listed
here is as in `2026-09-26_assumptions.md` (latest vintages, quarterly
averages, the two splices, bsvars with its hierarchical Minnesota prior,
in-window standardisation, posterior-median forecasts, fixed seeds, the
40-quarter walk-forward). This file records only what differs.

| Notebook | Question | Model | Sample | Folds |
|---|---|---|---|---|
| `2026-10-05_sbvar_final_ablation.ipynb` | Order 1 vs order 2, each with no expectations, the consensus measure, or the bond-implied measure | bsvars, 4 lags | 1996Q2-2026Q2 | 74 |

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
- **Inflation expectations**, optional seventh variable, always ordered
  last (so it responds to every shock within the quarter and nothing
  responds to it within the quarter). Two measures, both newly registered in
  `helpers/panel.py`:
  - `INFEXP_CONSENSUS`, Valet `INDINF_EXPECTTWOTHREE_Q`, consensus CPI
    forecast 2 to 3 years ahead. Rounded to 0.1 and almost flat at 2.0, so
    its within-window standard deviation is about 0.05 pp and
    standardisation mostly amplifies rounding. Own-lag prior mean zero.
  - `INFEXP_BOND`, Valet `INDINF_INFEXP_BOND_Q`, the nominal minus
    real-return bond yield spread. Moves between 1.0 and 4.6; carries
    liquidity and RRB-market noise, and RRB issuance stopped in 2022.
    Screened I(1), so own-lag prior mean is a random walk.
  Placing expectations last was a choice, not tested; first-in-order
  (expectations as predetermined) is the obvious alternative.
- **Common sample** is the window where all eight series exist, 1996Q2
  onward, set by the policy-rate splice; neither expectations series
  shortens it.
- **Impulse-response scaling** adds a USD/CAD shock scaled to +10% (a 10%
  CAD depreciation) beside the +100 bp policy and +10% commodity shocks.

## Findings

- **Order 2, no expectations is the pick.** The story chooses it and the
  data agree: a +100 bp policy surprise appreciates the CAD 3.9% on impact.
  Order 1 instead finds the Bank cutting 0.16 pp after a 10% depreciation,
  the wrong sign for an inflation targeter. Order 2 roughly doubles CPI
  total's response to policy (-0.47 pp peak against -0.26), because the
  exchange-rate channel is credited to policy rather than to FX shocks.
- **Ordering moves bsvars' forecasts.** Without expectations the two orders
  are within 3% of each other at horizons 1 to 3, but order 2 is 7% worse
  at 4 quarters and 29% worse at 8 (4.23 against 3.28 pp). From 4 quarters
  on no variant is significantly better than no-change, and beyond 5 every
  variant is worse than the AR(4). There is no pairwise test between
  variants, so the gap is unproven.
- **Expectations stay out of the core model.** Consensus makes horizons 3
  and 4 8 to 12% worse and flattens the policy path at 2.2%. Bond-implied
  makes horizons 1 to 3 4 to 6% worse and sends the policy path to 5.1% by
  2028Q2. Both help horizons 6 to 8 by 10 to 30%, where every model already
  loses to the AR(4). Both barely respond to shocks (at most 0.03 pp and
  0.11 pp), consistent with anchored expectations.
- **Skill.** All six beat no-change at 1 to 3 quarters (DM p at or below 0.03,
  except the consensus variants at 3 quarters). The no-change benchmark is
  the seasonal random walk, which flatters every model at 1 quarter.
