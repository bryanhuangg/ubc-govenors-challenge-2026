# Exploratory ETR and export-growth risk analysis

The executed [export-risk and ETR appendix notebook](../../../../notebooks/2026-10-15_export_risk_and_ETR_appendix.ipynb)
collects the main CPI/GDP alternatives, finite 5%/10% export-level scenarios,
paired response intervals, ETR primary responses and the full ordering/lag
grid. Its [assumptions](../../../../notebooks/2026-10-15_export_risk_appendix_assumptions.md)
record units, recovery dates, retained unstable draws and interpretation.
Run All reads embedded summaries offline and creates its own ignored log.
The public facade runs from any working directory:

```powershell
python tests/backtesting/ideas/etr_tariff_risk/risk_appendix.py --read
```

`slide_packet(saved)` exposes the same literal values and speaker notes used
by the editable PowerPoint builder. No model estimation occurs on reading.

The executed [export-level CPI comparison](../../../../notebooks/2026-10-14_US_export_levels_CPI.ipynb)
shows a matched baseline and 5% / 10% declines in Canadian nominal merchandise
exports to the United States for 2, 4 and 8 quarters from 2026Q4. The slide uses
eight quarters followed by full level recovery in 2028Q4. See its
[assumptions](../../../../notebooks/2026-10-14_export_levels_assumptions.md).
Run All replays embedded summaries and plots without R, raw draws or downloads.
The standalone public reading command is:

```powershell
python tests/backtesting/ideas/etr_tariff_risk/export_levels.py --read
```

It writes its own ignored reading cache and `results_log.csv` under
`reports/export_levels/`. Absolute CPI quantiles use paired baseline-plus-effect
draws. The matched export baseline differs from the separate full-history main
forecast. All original draws remain, including unstable draws. The notebook
metadata preserves the numerical calculation source and diagnostic evidence.

The latest presentation-method run is the executed English
[BoC-inspired tariff risk notebook](../../../../notebooks/2026-10-14_BoC_inspired_tariff_risk.ipynb),
with [its explicit bridge assumptions](../../../../notebooks/2026-10-14_BoC_tariff_bridge_assumptions.md).
It uses fixed 2024 six-group weights and a data-derived effective-taxable-share
proxy for ordinary sector easing. New standard-rate coverage changes use a
declared one-for-one bridge to Census ETR. These are our research assumptions,
not BoC numerical inputs or exact legal microsimulation. The original team p8
external-path method is the presentation experiment; p2 innovations remain a
different intervention in the appendix. Original main forecasts are unchanged.

Fresh arithmetic only, without estimation or downloads:

```powershell
py -3.12 tests/backtesting/ideas/etr_tariff_risk/adapted_calibration.py --boc-bridge --support data/raw/etr_joint_calibration_2026-10-14 --output reports/etr_boc_bridge/new_calibration
```

Omitting `--boc-bridge` computes the earlier relaxed outer-enclosure audit,
which is not approved as attainable scenario inputs. The saved notebook
reproduces all 14 point calibrations and verifies 24 direct original R runs,
six original/export pairs and unchanged four-chain gates. All prior/lag/order
comparisons and unstable draws remain visible. Its own reading log is under
`reports/etr_boc_bridge/results_log.csv`; raw outputs stay outside Git.
The existing `policy_components.py --estimate` entry point accepts the
`--point-bridge` analysis flag with a six-row primary-case calibration adapter;
the R estimator and its settings are unchanged. The former lower/upper
screening workflow remains the default and is not silently renamed.

[Read the executed notebook](../../../../notebooks/2026-10-13_tariff_risk_team_aligned_p8.ipynb)
and [assumptions](../../../../notebooks/2026-10-13_tariff_risk_assumptions.md).

The additional executed English notebooks include visible code provenance,
data sources, diagnostic failures and all final results:

- [Custom 2026 tariff-component risk comparison](../../../../notebooks/2026-10-13_2026_tariff_component_risk.ipynb)
  and [policy/calibration assumptions](../../../../notebooks/2026-10-13_2026_tariff_component_assumptions.md)
- [ETR innovation primary and prior check](../../../../notebooks/2026-10-13_ETR_innovation_responses.ipynb)
- [Complete ETR ordering/lag sensitivity](../../../../notebooks/2026-10-13_ETR_full_sensitivity.ipynb)
- [Daniel's conditional US-export-growth paths](../../../../notebooks/2026-10-13_Daniel_US_export_growth.ipynb)
- [Extension assumptions](../../../../notebooks/2026-10-13_ETR_extensions_assumptions.md)

**Original team SBVAR estimator, with an additional posterior-export and
scenario-analysis layer.** This is appendix research, not a replacement for
the team's main forecast, a pure tariff-policy shock or validation of hold.

## Code ownership

- The estimator and stochastic lag-shifting forecast loop are the team's
  unchanged `bsvars_fit.R`. The external interface is pinned to Luke Chan's
  `luke/oil-shock-test` commit
  `5b3e5e1fbb1cd7b8f9426cff7e6ed82ec8a7367f` (SHA256
  `c9c42c07ccbb5ebad02f6887cd8d9ec6370b2a09c9f6237278416a21cf694cd1`).
  Original six-variable fits use the unchanged original main script.
- Luke's oil/gas notebooks supply the p8/seed-1 settings and external-path
  comparison method. Team-style differences of forecast medians are kept
  separate from the added paired-draw posterior analysis.
- `run.py` and `engine/` are Irissie's analysis layer, prepared with Codex
  assistance: output orchestration, export after estimation, diagnostics,
  numerical audits and plots. They implement no substitute estimator.
- Team Python interfaces are credited as references. Actual saved fits call
  the documented team R CLI directly; they are not claimed as Python-bridge
  calls. No v8 bridge or proxy FX/GDP shock is used.

This is a standalone evaluation idea, not an installed subpackage. The public
entry points are `run.py` (ETR external paths) and `extensions.py` (ETR
innovations and export paths), plus `policy_components.py` (2026 tariff-component
calibration and comparison); no setuptools package mapping changes are needed.
Generated files go to `reports/` or an explicitly selected output directory.

## Custom 2026 tariff components

The new comparison translates the user-approved additional 10% tariff on
currently CUSMA-free goods outside retained Section 232/338 measures, and
withdrawal of Section 338 additional 50% duties, into two ETR measures. It
does not use the superseded July 2025 5/2/13 ratio bridge. Current bans remain
fixed and their volume losses are unquantified. October 13 policy coverage is
frozen, rather than predicting announced subsequent or future policy changes.

HTS10/program/rate-provision records reconcile with the frozen Q2 dollar totals.
Entry-specific material/use/patent conditions remain unobserved. Both broad
screening endpoints are disclosed, with no selected midpoint; they are not
exact legal or probabilistic bounds. The reference input is computational,
not observed October ETR or a complete current-policy forecast. Paired
differences are reported, not absolute current-policy predictions.

The p8 external paths start changing in 2026Q4; their unchanged ten-quarter
forecast ends 2028Q4. P2 ETR innovations use the same calibrated initial
change, followed by endogenous dynamics. They do not implement a permanent
tariff path. All existing prior/order/lag checks remain. The main full-history
six-variable p8 forecast is preserved.

```powershell
python tests/backtesting/ideas/etr_tariff_risk/policy_components.py --check
python tests/backtesting/ideas/etr_tariff_risk/policy_components.py --read
python tests/backtesting/ideas/etr_tariff_risk/policy_components.py --calibrate <fresh-calibration-directory>
```

Run All replays hash-checked saved CSV/JSON evidence and source code, writes its
own ignored log, and performs no estimation or downloads. For an explicit raw
rerun, `--estimate` requires `--calibration`, `--external-run`,
`--aggregate-innovations`, `--weighted-innovations`, `--repo` and a fresh
`--output`. The first is the directory produced by `--calibrate`; the next
three are completed audited raw studies with retained draws. Configure
`RSCRIPT` and the R library using the existing project mechanism. No raw draws
are embedded in Git. The unchanged external R runs all cases directly; the
unchanged innovation fits are reused because their historical inputs and
estimation settings do not change. `--validated-direct-run` can instead
recheck completed direct R runs and write analysis in a fresh directory; this
never replaces their outputs or claims another new set of R fits.

The recorded comparison verifies 48 original R runs and 12 seed1 export pairs.
Posterior objects and ending RNG states remain identical. The aggregate prior
comparison uses the existing stationary=True fit with byte-identical input
to stationary=False. Native FX responses retain all finite 100-log draws;
four optional exponentiated-FX tail means overflowed in the preliminary
analysis and are disclosed rather than repaired by discarding unstable draws.

GDP escalation medians are negative at the common endpoint, while CPI medians
disagree across p8 paths and p2 innovations. Wide posterior intervals,
substantial instability and large extrapolation keep these as appendix
research. They do not validate hold or identify tariff causality.

## Read and check without fitting

Run All in the committed notebook to replay hash-checked summary evidence
embedded in its metadata. This creates an ignored reading cache and report
under `reports/etr_tariff_risk/`, with no downloads or estimation. Embedded
evidence includes small saved CSV/JSON outputs, source references and trace
figures; it does **not** include posterior RDS files or binary draw arrays.

```powershell
python tests/backtesting/ideas/etr_tariff_risk/run.py --check
python tests/backtesting/ideas/etr_tariff_risk/run.py --verify-saved <raw-run-directory>
```

`--verify-saved` needs the retained raw run, which stays outside Git. It checks
original/export forecast equality, posterior/RNG equality across paths and
recomputes the fixed MCMC gate from the saved diagnostic tables.

## Re-estimate explicitly

Install the project as described in the repository README. The recorded run
used R 4.5.2, bsvars 4.0, posterior 1.7.0 and Python 3.13.7. R package
`posterior` is needed for the added diagnostics. Configure `RSCRIPT` using the
existing project mechanism and set `R_LIBS_USER` if using an isolated library.
The runner inherits these settings; it never installs software or refreshes
data.

If the pinned Git object is unavailable in a fresh clone, fetch it explicitly:

```powershell
git fetch origin 5b3e5e1fbb1cd7b8f9426cff7e6ed82ec8a7367f
python tests/backtesting/ideas/etr_tariff_risk/run.py --prepare-only
python tests/backtesting/ideas/etr_tariff_risk/run.py --estimate --output <fresh-output-directory>
```

Each estimation request creates a fresh output directory. The runner extracts
the exact pinned team code under that directory and leaves `src/models/`
unchanged. It runs the frozen full-history six-variable baseline, the
same-sample four-chain p8 control, then the two four-chain ETR models and their
three paths. It stops on a failed numerical or MCMC gate; no automatic prior,
budget or threshold adjustment is permitted. Raw retained draws stay in the
new output directory. The committed notebook continues to describe its
recorded experiment; a rerun does not silently replace its evidence.

## Official-scenario provenance review (October 13, 2026)

The [policy-conversion review](../../../../references/2026-10-13_tariff_scenario_translation.md)
separates historical official BoC assumptions, current operative policy, and
new calibration assumptions. Adapted official scenarios remain pending:
no newly calibrated input or model result is supplied by that review.
The saved +1pp exercises are unit responses; the October additions/338
withdrawals are custom component stress tests, not official BoC easing or
escalation. Neither the old 5/2/13 ratio bridge nor the custom component
endpoints should be substituted for reviewed updated-policy inputs.
The source ledger also records the current general Section 301 tariff and
the end of old IEEPA collection. Recorded experiments remain unchanged.
The [confirmed design and frozen-data sufficiency audit](../../../../references/2026-10-13_confirmed_tariff_design.md)
records the subsequent human selections: two escalation overlap variants,
sector easing with 338 retained as primary, and 338 half/withdrawal checks.
No numerical input is silently inferred from missing material, US-content or
duty-component information. The omitted copper question was expanded separately.
The [copper expansion review](../../../../references/2026-10-13_copper_adaptation_review.md)
now supplies proposed questions 7/8, current legal treatment and a disjoint
frozen reporting-cell audit. The human subsequently confirmed expanded commodity
coverage and withdrawal of copper concessions (7A/8A). All eight choices and
seven planned cases are frozen under `data/raw/etr_adaptation_2026-10-13/`.
The [executed English readiness notebook](../../../../notebooks/2026-10-13_adapted_tariff_calibration_preflight.ipynb)
checks these files, reconciles Q2 totals and displays conditional component
arithmetic without claiming complete numeric inputs. Its seven code cells
pass; it performs no model estimation, downloads or draw filtering.
Unknown taxable shares/use conditions and separate duty components require
data or a reviewed calibration-uncertainty treatment; the saved custom shocks
are not silently reused. No new forecast result is claimed.

## Interpretation

The input window is 2015Q1–2026Q2: 46 quarters, or 38 regression observations
at p8. Both measures and both path types have 90% intervals containing zero
for all six variables and ten quarters. All three p8 MCMC gates passed, but
the unstable-draw fraction remains about 40%–42%, including the matched
six-variable control. No unstable draw is removed.

The persistent CPI response median changes sign between p2 and p8. The earlier
p1/p2/p4 study is retained as saved evidence in the notebook; its source data,
priors and 1,000/5,000 per-chain budget match the p8 comparison. Neither lag
nor prior was selected by whether it supported a policy story. Event
probabilities are not estimated, and these scenarios do not compare the
welfare consequences of forced hold/hike/cut policies.

## ETR innovations and Daniel's export paths

Run All in the three extension notebooks reads hash-checked saved evidence,
executes the displayed analysis/plotting code and appends its own ignored log
under `reports/etr_extensions/`. Estimation is off by default. The primary
notebook embeds the shared summary packet; it is committed with the other two.
All three show the unchanged team R source verbatim, the new analysis functions,
and a table separating direct team reuse, references and new Irissie/Codex code.

The new public facade checks 26 frozen files across the two dated input folders:

```powershell
python tests/backtesting/ideas/etr_tariff_risk/extensions.py --check
python tests/backtesting/ideas/etr_tariff_risk/extensions.py --verify-saved <raw-run-directory>
python tests/backtesting/ideas/etr_tariff_risk/extensions.py --prepare-only --experiment exports --output <fresh-output-directory>
```

Explicit fresh estimation uses the recorded software versions above, the
existing `RSCRIPT` lookup, the unchanged original R and pinned team external
R. Every request starts with the original full-history p8/seed1 baseline
and an original/export byte check. Extension-specific matched six-variable
four-chain controls follow. No completed result is overwritten.

```powershell
python tests/backtesting/ideas/etr_tariff_risk/extensions.py --estimate --experiment innovations --measurement both --output <fresh-output-directory>
python tests/backtesting/ideas/etr_tariff_risk/extensions.py --estimate --experiment exports --output <different-fresh-output-directory>
```

The innovation runner stops at the first failed numerical or MCMC gate. Only
when explicitly adding `--fixed-budget-followup` does it permit the authorized
single 5,000-burn/20,000-retained follow-up for a failed ETR configuration;
controls never receive this follow-up. Initial failures remain on disk. Priors,
lags, orders, seeds and thresholds are never selected by the response direction.
Storage preflight can stop a run without deleting results. Allow several GB
for raw draws; small summary evidence only is embedded in Git notebooks.

ETR innovation research uses p2, p1/p4 sensitivities, three recursive orders
and the p2 ETR-prior comparison on identical level data. Each draw is normalized
to +1 pp ETR on impact; this is an innovation followed by model dynamics, not
a permanently higher external ETR path. All ten final weighted configurations
pass the fixed computational gate after four explicitly authorized follow-ups.
Their unstable-draw fractions remain 45.105%–63.021%; no draw is dropped.

The export study uses the team's p8 external-path interface and four chains.
Reference annualized export growth is zero. Stress growth is -1 pp for ten
quarters or only the first quarter. Exports are **nominal merchandise exports
to the US in CAD**, from StatCan 12-10-0127-01, v1001838700. They are not real
export volumes or services. Early GDP responses are negative, later intervals
widen, and policy-rate intervals contain zero throughout. The unexpected
appreciating USD/CAD response remains visible. The unstable-draw fraction is
50.935%, with all draws retained.

Data sources and retrieval vintages are in the notebooks and
`data/raw/etr_extensions_2026-10-13/data_sources.csv` / `source_metadata.json`.
Both ETR measures and the export experiment share 46 complete quarters through
2026Q2 and identical six macro columns. No incomplete Q3 is used. None of these
studies identifies pure tariff policy, estimates event probabilities, or
independently establishes a hold/hike/cut recommendation.
