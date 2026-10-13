# Exploratory ETR-path risk analysis

[Read the executed notebook](../../../../notebooks/2026-10-13_tariff_risk_team_aligned_p8.ipynb)
and [assumptions](../../../../notebooks/2026-10-13_tariff_risk_assumptions.md).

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
entry point is `run.py`; no setuptools package mapping changes are needed.
Generated files go to `reports/` or an explicitly selected output directory.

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
