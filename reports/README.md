# Reports

Generated output lands here. Everything in this folder except this file is
gitignored, so scratch runs cost nothing and never show up in `git status`.

- `backtesting/results_log.csv` — every backtest run appends rows here unless
  given another `log_path`.
- `sbvar/results_log.csv` — the lag-ablation rows from `notebooks/2026-09-24_sbvar.ipynb`.
- `ablation/results_log.csv` — the model-by-lag rows from `notebooks/2026-09-24_model_ablation.ipynb`.
- `alternatives/results_log.csv` — the variable-swap rows from `notebooks/2026-09-26_variable_ablation.ipynb`.
- `backtesting/quick_runs.csv` — the scratch log `backtesting.quick_run` appends to by default.
- `model_search/<target>_round1_a/`, `_round1_b/`, `_round2/`, `_drop/`,
  `_estimator/` — per-fold errors of every variant in
  `notebooks/2026-10-03_model_search.ipynb` (`backtesting.ideas.model_search`),
  cached so the notebook re-scores without re-estimating. Not committed; the
  notebook's outputs carry the results. Delete a folder to re-run that part
  (the whole thing is about an hour with eight processes).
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
