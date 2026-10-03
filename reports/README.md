# Reports

Generated output lands here. Everything in this folder except this file is
gitignored, so scratch runs cost nothing and never show up in `git status`.

- `backtesting/results_log.csv` — every backtest run appends rows here unless
  given another `log_path`.
- `sbvar/results_log.csv` — the lag-ablation rows from `notebooks/2026-09-24_sbvar.ipynb`.
- `ablation/results_log.csv` — the model-by-lag rows from `notebooks/2026-09-24_model_ablation.ipynb`.
- `alternatives/results_log.csv` — the variable-swap rows from `notebooks/2026-09-26_variable_ablation.ipynb`.
- `eda/<slug>/` — one folder per screened variable, from `python -m eda` or
  `screen.save(...)`: `report.md` (verdict first), `summary.json` (every
  number), `figures/`.
- `eda/ranking.csv` and `eda/ranking.md` — one row per candidate in
  `tests/eda/candidates.csv`, from `python -m eda.screen_candidates`. The
  reports and ranking from the 2026-10-03 batch are committed (force-added)
  so the team can read them on GitHub; figures are not.

To keep a report the team should see, add it deliberately:

```bash
git add -f reports/eda/<slug>/report.md reports/eda/<slug>/summary.json
```

Backtest results will become one file per deliberate run, so nothing is ever
appended to a file two people might both edit.
