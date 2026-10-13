# Custom 2026 tariff-component stress tests

**Original team SBVAR estimator, with an additional posterior-export and scenario-analysis layer.**

These are exploratory appendix experiments, not official BoC forecasts or
identified tariff-policy causal effects. The rejected July 2025 5/2/13 ratio
bridge is not used.

## Policy-to-ETR bridge

The user approved (1) an additional 10% tariff on currently CUSMA-free goods
outside retained Section 232/338 measures, without stacking that new tariff;
(2) removal of Section 338 additional 50% duties, with other measures retained.
Current import bans are unchanged. The analysis quantifies only tariff
components, not their ban, trade-volume, substitution or retaliation effects.

The legal coverage snapshot is October 13, 2026, USITC Revision 21. The stress
test freezes that snapshot; it does not project announced subsequent changes,
including December 4 polysilicon measures. Public HTS10/program/rate-provision
data cannot resolve all material, use, patent or entry-specific conditions.
Both outer screening endpoints are shown, without a selected midpoint. They
are conditional coverage arithmetic, not probabilistic or exact legal bounds.

The basket and USMCA utilization are frozen at complete 2026Q2. Aggregate
weights use its import values. The weighted measure uses the existing 2024
six-group weights and Q2 product shares within each group. No historical ETR
value is replaced. The statutory increment is assumed fully collected on the
assumed covered value; new avoidance and collection shortfalls are omitted.

The escalation increment is 10 times the eligible import share. The reduction
is minus 50 times the Section 338 covered share. Thus a legal 10% tariff is
not an ETR of 10%, and the two ETR measures need not have the same change.

The finite computational reference is Q2 ETR plus the selected covered
Section 338 component from Q4 onward; Q3 is common at the Q2 anchor. This
reference omits other common post-Q2 components and is **not observed October
ETR or a complete current-policy baseline**. The reported paired scenario
differences are invariant to a common reference in this fixed linear model;
absolute CPI/GDP levels are not presented as current-policy forecasts.

## Models and timing

Both historical panels have 46 complete quarters, 2015Q1–2026Q2. No incomplete
Q3 enters estimation. The full-history 121-quarter six-variable p8/seed1 team
forecast remains unchanged and separate. Historical data and prior controls
are identical to the completed, audited experiments.

- External paths: six endogenous variables, p8, four seeds 1–4, burn 1,000,
  retained 5,000 per chain. Unchanged Luke branch R at commit
  `5b3e5e1fbb1cd7b8f9426cff7e6ed82ec8a7367f`, SHA256
  `c9c42c07ccbb5ebad02f6887cd8d9ec6370b2a09c9f6237278416a21cf694cd1`.
  Contemporaneous ETR in percentage levels is the external regressor; there
  is no equation or added lag for it. The ten-quarter forecast is Q3 2026 to
  Q4 2028; policy changes apply from Q4 and remain for its remaining nine
  quarters. The original stochastic lag-shifting forecast loop is retained.
- Innovations: original main R, seven endogenous variables, p2 primary,
  levels ETR, main order BCPI, ETR, USD/CAD, GDP growth, unemployment, CPI,
  policy rate. Each retained response is normalized to 1pp ETR on impact
  and multiplied by the calibrated component change. Impact is dated Q4
  2026, followed by endogenous dynamics. This does **not** implement a
  permanent tariff path. The stationary=True/False prior check, p1/p4 and
  three orders remain visible; no preferred sign or prior is selected.

Stationary flags refer to own-lag prior means, not data differencing.
Standardization=True, shrink=1, hyper_s_AA=10, no pulse dummies. Four-chain
posterior fits are reused for innovation scaling because historical inputs
and estimation settings do not change. Previous authorized fixed-budget
follow-ups and initial failures are retained; no new budget adjustment is made.

## Audits and interpretation

The external cases are run directly through unchanged team R for every
measurement, coverage endpoint, case and seed. Seed 1 additionally exports
surviving draws after the original script completes; original/export forecast
files, posterior objects and ending RNG states must agree exactly.
Analytical paired differences are an audit of the identical linear forecast
recursions, not a substitute estimator or prediction algorithm. The uniformly
authorized tolerance is `1e-10 + 64*eps*max(1,abs(reference),abs(scenario),abs(effect))`.

All retained draws, including unstable ones, are kept. Existing Rhat≤1.01,
bulk/tail ESS≥400 and finite-MCSE gates apply. Reused posterior diagnostics are
identified as reused, not described as newly sampled chains. Nonzero scalar
rescaling preserves rank diagnostic results; deterministic zero-effect periods
are not convergence failures. Neither a diagnostic pass nor an assumed
external input establishes tariff causality.

Posterior 68%/90% intervals are conditional on each screening endpoint.
Coverage endpoints are shown separately and are not merged into a claimed
90% policy interval. USD/CAD is reported in the original 100-log units;
positive means Canadian-dollar depreciation. Larger calibrated changes are
linear extrapolations beyond the earlier +1pp exercise. P2 innovation and p8
external results have different dynamics and priors and are not replications
of the same counterfactual. Conclusions must acknowledge that dependence.

No event probabilities are inferred from Luke's unpublished screenshot test.
These experiments do not compare the costs of forced hold/hike/cut decisions
and cannot independently validate a hold recommendation.
