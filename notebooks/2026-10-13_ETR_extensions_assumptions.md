# ETR innovation and US-export-growth extensions

**Original team SBVAR estimator, with an additional posterior-export and
scenario-analysis layer.** All results are exploratory appendix evidence.

## Team source and additional code

The original `src/models/bsvars_fit.R` is unchanged. Its recorded Windows raw
SHA256 is `6cb3091f191b56e07403ff408c15e90658b496a119df88d547a2a335896adacb`;
canonical LF hash is
`ed4fb62da4f7a1b286411932538fde4fb644b7d05906c24291713ded39bbe7cc`.
Seven-variable estimates use this script's existing data/order/lag interface.
No alternate estimator, custom R bridge or v8 implementation is used.

The export study uses Luke Chan's existing external-path interface from
`luke/oil-shock-test`, commit `5b3e5e1fbb1cd7b8f9426cff7e6ed82ec8a7367f`,
R-file SHA256 `c9c42c07ccbb5ebad02f6887cd8d9ec6370b2a09c9f6237278416a21cf694cd1`.
The team's priors, estimation and manual stochastic lag-shifting forecasts
remain intact. The model code belongs to its team contributors. Luke's
oil/gas method supplies the external-path comparison and p8/seed1 convention.

New analysis for Irissie Yang, with Codex assistance, covers data checks and
growth construction, frozen designs/paths, CLI orchestration, exporting the
surviving original posterior, normalization, paired differences, diagnostic
checks, fixed follow-ups and plots. `helpers.panel.apply_transform` and
`models._r.rscript_path` are direct team-helper reuse in the new notebook and
portable rerun path. Model bridge APIs are references, not the actual saved
estimation call chain. The notebooks label these distinctions explicitly.

## Data and vintages

- The six macro series reuse the unchanged panel retrieved at
  2026-10-12T01:42:45 UTC: BCPI M.BCPI, GDP v62305752, unemployment v2062815,
  CPI STATIC_TOTALCPICHANGE, USD/CAD v37426/FXMUSDCAD splice and policy rate
  V39079/v122530-minus-0.25 splice. Team transformations remain unchanged.
- Common extension sample: 46 complete quarters, 2015Q1–2026Q2. Original
  six-variable p8 full-history main forecast: 121 quarters, 1996Q2–2026Q2.
  Same-sample six-variable controls separate sample/lag changes from ETR.
- ETR is US Census calculated duties divided by imports for consumption
  from Canada times 100. It is not Canada's import tariff. Fixed weighting
  uses 2024 US mirror-import shares across six groups: HS27, HS72+73, HS76,
  HS87, HS44 and other. It reduces between-group mix only. No strict-HS2
  missing values are filled or substituted into the main experiment.
- Exports use StatCan 12-10-0127-01, v1001838700: Canada, Export, United States,
  Balance of payments, Seasonally adjusted. Levels are nominal CAD millions
  of merchandise exports, excluding services. The source ZIP download time
  and SHA256 are in `data/raw/etr_extensions_2026-10-13/source_metadata.json`.
  This is a later export-source vintage alongside the frozen macro panel.
- Export growth is `100*((X_t/X_(t-1))**4-1)`. The observed 2014Q4 level
  supplies 2015Q1. Growth transformation does not prove stationarity. The
  source quarterly values agree with the independent monthly sum across
  118 quarters within CAD 0.1 million rounding.
- No data refresh, incomplete 2026Q3, pre-2015 ETR backfill, outlier trimming,
  alternative variable substitution or statutory-10% mapping is used.

Each notebook displays provider links, vector names, units and transformations.
Exact committed CSV bytes are frozen by directory attributes and SHA256 files.

## Endogenous ETR innovation experiment

ETR stays in percent levels. Main order is BCPI_GROWTH, ETR, USDCAD,
GDP_GROWTH, UNEMP, CPI_TOTAL, POLICY_RATE. p2 is the research primary. p1 and
p4 are prespecified sensitivities, not selected as optimal. The prior check
uses p2/main order with ETR stationary=False and True on identical panel bytes.
This changes the own-lag prior mean from one to zero without transforming the
ETR data and does not enforce stable posterior dynamics.

Main recursive ordering excludes an immediate ETR effect on BCPI while allowing
same-quarter macro responses. Alternatives put ETR first, or put USD/CAD before
ETR. They impose different contemporaneous restrictions rather than establish
exogenous tariff policy. The duty ratio responds to import mix and other
conditions, even under fixed group weights.

Seeds are 1–4, 1,000 burn-in and 5,000 retained draws per chain. Standardize=True,
shrink=1, hyper_s_AA=10, no dummies, forecasts ten quarters, IRFs h0–h16. Normalize
each original IRF draw to +1 pp ETR at h0, then calculate quantiles. Future
structural innovations are zero. This is not a permanently higher ETR path.

Four weighted sensitivity configurations initially failed the unchanged MCMC
gate. The user authorized at most one fixed follow-up per failed configuration,
with 5,000 burn-in and 20,000 retained draws per chain. The four are main p1,
ETR-first p1, ETR-first p4 and FX-before-ETR p1. All original failures remain.
No prior, order, lag, seed, normalization, data or algorithm changed. Primary
p2 and its prior comparison retain the original budget. Other sensitivity
budgets differ only where explicitly followed up; the tables state them.

All ten final weighted configurations pass computational checks. Largest Rhat
is 1.006514; smallest bulk ESS 680.37 and tail ESS 1405.29. Their unstable-draw
fractions remain 45.105%–63.021%. All draws remain. Primary medians are similar
between aggregate and fixed-weight ETR, with wide intervals. Unexpected signs,
including declining unemployment medians, remain visible. The full sensitivity
notebook shows all five outcomes at every horizon for every order/lag choice.

## Daniel's conditional export-growth paths

Six original endogenous variables, original order, p8, four chains, the same
46-quarter sample and the same baseline priors/budgets as the team p8 comparison.
US_EXPORT_GROWTH is one contemporaneous external regressor, with no own equation
or export lags. The team's stationary flag is ignored for an external column.

User-approved reference: zero annualized export growth, an unchanged nominal
export level. Stress paths are -1 pp annualized growth for ten quarters, or
only the first quarter then zero. A -1 pp annualized rate means about -0.251%
quarterly level growth. Under the temporary path, returning growth to zero
does not recover the lost level. No tariff-to-export elasticity is imposed.

Four-chain gate passes: max Rhat 1.004515, min bulk ESS 632.22, min tail ESS
1368.84. Unstable draws remain 50.935%. Short-horizon GDP growth falls; later
intervals widen and policy-rate intervals include zero throughout. The
persistent USD/CAD response points toward appreciation and is retained as an
unexpected result. Nominal export movements include prices and exchange rates.
Exogeneity is an assumption, so this is not an identified export-demand causal
shock or a substitute label for an ETR innovation.

## Audit and use

Original/export forecast and IRF output bytes match. All retained normalized
responses were checked. The weighted audit covers 112 file pairs across
14 four-chain attempts. Export posterior arrays/RDS and forecast-ending RNG
states match across paths. Paired numerical validation uses the user-approved
scale-aware floating-point bound, with no change to Rhat/ESS gates.

Rhat <=1.01, bulk/tail ESS >=400 and finite MCSE apply to all monitored
nonconstant quantities. No stable-draw fraction gate was prespecified and no
unstable draw is discarded. Temporary storage stops were resolved by lossless
NTFS compression, preserving all logical hashes, paths and draws.

R 4.5.2, bsvars 4.0, posterior 1.7.0, Python 3.13.7. The manual team forecasting
algorithm remains in use. These results are appendix evidence, do not estimate
event probabilities and cannot independently validate hold, hike or cut.
ETR and export-channel losses should not be added as independent effects.
