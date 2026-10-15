# Reports

`risk_appendix/` contains the offline reading cache, recreated figures and
`results_log.csv` for `notebooks/2026-10-15_export_risk_and_ETR_appendix.ipynb`.
It covers both main export-risk slide options and their ETR/export appendix.
All posterior evidence remains frozen and no estimator runs on reading.

Generated output lands here. Everything in this folder except this file is
gitignored, so scratch runs cost nothing and never show up in `git status`.

- `backtesting/results_log.csv` — every backtest run appends rows here unless
  given another `log_path`.
- `etr_boc_bridge/` — the executed 2026-10-14 BoC-inspired tariff-risk notebook's
  recreated figures and own `results_log.csv`. Reading verifies the embedded
  original-R evidence and reproduces point calibration; it starts no new fit.
  Fresh raw model runs use a distinct explicitly selected output directory.
- `sbvar/results_log.csv` — the lag-ablation rows from `notebooks/2026-09-24_sbvar.ipynb`.
- `ablation/results_log.csv` — the model-by-lag rows from `notebooks/2026-09-24_model_ablation.ipynb`.
- `alternatives/results_log.csv` — the variable-swap rows from `notebooks/2026-09-26_variable_ablation.ipynb`.
- `ordering_ablation/` — `notebooks/2026-10-05_sbvar_ordering_ablation.ipynb`: the
  ordering-by-expectations backtest rows in `results_log.csv`, plus the
  impulse-response summary, forecasts and figures.
- `lag_ablation/` — `notebooks/2026-10-05_sbvar_lag_ablation.ipynb`: backtest rows by lag
  length, forecasts, impulse responses and the comparison against the MPR.
- `covid_dummies/` — `notebooks/2026-10-05_sbvar_covid_dummies.ipynb`: the same outputs, with
  and without pulse dummies for 2020Q2 and 2020Q3.
- `final_model/` — `notebooks/2026-10-06_sbvar_cpi_total.ipynb`: the forecast, impulse
  responses, per-fold backtest errors and the comparison against the MPR for the final model.
- `bcpi_growth/` — `notebooks/2026-10-05_sbvar_bcpi_growth.ipynb`: BCPI growth against BCPI
  in levels.
- `cpi_trim/` — `notebooks/2026-10-06_sbvar_cpi_trim.ipynb`: the final model with CPI-trim in
  place of CPI total: both forecasts and policy-rate paths, responses and backtests.
- `policy_paths/` — `notebooks/2026-10-11_sbvar_policy_paths.ipynb`: hold, hike now, or hold
  and hike later, imposed on both models: paths, the policy shocks needed and the cost of waiting.
- `okun/` — `notebooks/2026-10-11_okun_slack_check.ipynb`: the slack checks against the Bank's
  output gap (`slack_checks.csv`, the slide 15 data), the window and drifting-u* tables and figures.
- `etr_tariff_risk/` — `notebooks/2026-10-13_tariff_risk_team_aligned_p8.ipynb`:
  saved-evidence reading caches and `notebook/results_log.csv`; explicit fresh
  runs contain the pinned-source p8 controls, ETR paths, retained draws,
  validation and diagnostics. See `tests/backtesting/ideas/etr_tariff_risk/README.md`.
- `etr_extensions/` — the 2026-10-13 ETR innovation, complete sensitivity and
  Daniel US-export-growth notebooks: hash-checked saved-evidence caches and
  per-notebook `results_log.csv` files. Explicit fresh runs retain original R
  outputs, posterior exports and diagnostics in separate directories. See the
  same evaluation README for the `extensions.py` public entry point.
- `export_levels/` — the executed `2026-10-14_US_export_levels_CPI.ipynb`:
  hash-checked baseline and finite 5% / 10% Canada-to-US export-level CPI
  forecasts, recreated figures and its own `results_log.csv`. Run All reads
  saved summaries without downloads, R or estimation. The slide uses the
  eight-quarter cases from 2026Q4, with full level recovery in 2028Q4.
- `etr_policy_components/` — `notebooks/2026-10-13_2026_tariff_component_risk.ipynb`:
  hash-checked reading caches, comparison figures and its own `results_log.csv`.
  Fresh raw runs and the preserved preliminary-analysis failures remain in the
  explicitly selected external output directory. The public entry point is
  `tests/backtesting/ideas/etr_tariff_risk/policy_components.py`.
- `etr_adaptation/` — the confirmed eight-choice policy calibration readiness
  notebook's separate audit tables, status and `results_log.csv`. The audit
  executes no R estimator and produces no complete scenario shocks or forecasts.
  An explicitly selected external output directory may hold these audit tables.
- `eda/<slug>/` — one folder per screened variable, from `python -m eda` or
  `screen.save(...)`: `report.md` (verdict first), `summary.json` (every
  number), `figures/`.
- `eda/<date>_variable_search/` — one batch of `python -m eda.screen_candidates`:
  a folder per candidate in `tests/eda/candidates.csv` plus `ranking.csv`
  and `ranking.md`. The 2026-10-03 batch is committed (force-added, without
  figures) so the team can read it on GitHub.

To keep a report the team should see, add it deliberately:

```bash
git add -f reports/eda/<slug>/report.md reports/eda/<slug>/summary.json
```

Backtest results will become one file per deliberate run, so nothing is ever
appended to a file two people might both edit.
