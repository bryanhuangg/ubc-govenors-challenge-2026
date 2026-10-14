# Exploratory ETR-path SBVAR: team-aligned p8 comparison

**Original team SBVAR estimator, with an additional posterior-export and
scenario-analysis layer.** Analysis-specific code was prepared for Irissie
Yang with Codex assistance. Team estimator code is credited separately.

## Team alignment and sample limit

Endogenous order: BCPI_GROWTH, USDCAD, GDP_GROWTH, UNEMP, CPI_TOTAL,
POLICY_RATE. Match Luke's oil/gas notebooks at p8, seed 1, 1,000 burn-in,
5,000 retained draws and ten quarters, 2026Q3–2028Q4. Extra seeds 2/3/4 serve
the diagnostic layer. Seed-1 member-style displays stay separate from pooled
paired-effect summaries.

The team full-history baseline uses the original frozen 121-quarter panel,
1996Q2–2026Q2. ETR fits have only 46 complete quarters, 2015Q1–2026Q2; there
are 38 regression observations at p8. The same-sample six-variable p8 control
separates shortening the sample from adding ETR. Adding ETR also re-estimates
coefficients, so each specified path is compared against that model's own
no-move reference, not artificially anchored to the full-history forecast.

## Estimation, inputs and paths

- Unchanged Gaussian homoskedastic bsvars estimator, recursive endogenous
  order and hierarchical priors. Own-lag prior mean zero for BCPI_GROWTH,
  GDP_GROWTH, UNEMP and CPI_TOTAL; random-walk mean for USDCAD/POLICY_RATE.
- Standardize=True, shrink=1, hyper_s_AA=10, no dummies. Preserve the team's
  manual stochastic forecast recursion; do not use bsvars::forecast().
- Six endogenous variables plus one current external ETR regressor. ETR has
  no own equation, structural innovation or stationary flag in this model.
- Aggregate observed ETR and fixed-2024 six-group observed ETR are estimated
  separately. Inputs and raw CSV bytes stay frozen; no pre-2015 backfill or
  incomplete Q3, and no assumed FX/GDP shock.
- ETR percentage levels, not fuel-price growth. References hold at each
  measure's 2026Q2 value: 3.032557906597267% and 3.603877406366224%.
- Persistent stress: reference +1pp for all ten quarters. Temporary stress:
  reference +1pp in 2026Q3 only, then reference. Neither means ETR=10% or has
  an estimated occurrence probability.

## Provenance and verification

Pinned Luke external-interface source: commit
`5b3e5e1fbb1cd7b8f9426cff7e6ed82ec8a7367f`; R SHA256
`c9c42c07ccbb5ebad02f6887cd8d9ec6370b2a09c9f6237278416a21cf694cd1`.
Original local main R SHA256:
`6cb3091f191b56e07403ff408c15e90658b496a119df88d547a2a335896adacb`.
Its LF Git-blob SHA256 is
`ed4fb62da4f7a1b286411932538fde4fb644b7d05906c24291713ded39bbe7cc`.
Line-ending differences are recorded, not model edits.

All original/export forecasts are checked byte-for-byte. Posterior arrays,
all retained posterior objects and forecast-end RNG agree across paths.
Export advances no RNG. The original full-history CPI/GDP/unemployment/policy
forecast medians match the previously saved baseline exactly (maximum
absolute error 0). The original 246 tracked files remained unchanged.

Additional paired effects subtract matching original forecast draws.
Their 68%/90% intervals are pointwise posterior parameter intervals for
conditional differences, not level predictive intervals. Team-style
differences of forecast medians are shown separately.

## Fixed gates and numerical amendment

Four-chain rank/folded split Rhat <=1.01, bulk/tail ESS >=400 and finite
MCSE/diagnostics for every monitored stochastic parameter and derived effect.
Deterministic restrictions are labelled separately. No draws are filtered.
No dynamic-stability fraction cutoff was prespecified.

The original absolute-only paired recursion tolerance stopped the earlier
p2 run on cancellation of two forecasts near 128,000. The explicitly
authorized numerical-only amendment applies uniformly to every retained
point: error <= 1e-10 + 64×float64 epsilon×max(1, |reference|, |scenario|,
|independently propagated effect|). The failed record is retained. No source,
data, forecast values, draws, RNG, statistical gate or budget changed.

## Results and presentation status

All three p8 configurations passed their MCMC gate. All 120 variable-quarter-
path 90% intervals contain zero for each ETR model. Unstable-draw fractions
are 41.545% for the matched control, 40.405% for aggregate ETR and 39.985% for
weighted ETR. Instability is not a formal gate pass or failure here.

At 2028Q4 under the persistent path, pooled median CPI effects change sign
from p2 (+0.237pp aggregate / +0.233pp weighted) to p8
(-0.258pp / -0.223pp). Preserve both. The earlier p1/p2/p4 study remains
separate; p8 was added to align with members, not chosen for preferred signs.

These are exploratory conditional ETR-path responses. They do not identify
pure tariff causality, estimate event probabilities or independently validate
hold. Policy-rate forecasts describe fitted historical responses, not an
optimal-policy comparison. Keep this evidence in the appendix. Luke's
unpublished probability-table test is parked.

Recorded software: R 4.5.2, bsvars 4.0, posterior 1.7.0, Python 3.13.7.
See the [evaluation README](../tests/backtesting/ideas/etr_tariff_risk/README.md)
for provenance, replay and explicit re-estimation commands.
