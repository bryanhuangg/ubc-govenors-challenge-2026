# Reports

Generated output lands here. Everything in this folder except this file is
gitignored, so scratch runs cost nothing and never show up in `git status`.

- `backtesting/results_log.csv` — every backtest run appends rows here unless
  given another `log_path`.
- `sbvar/results_log.csv` — the lag-ablation rows from `notebooks/sbvar_2026-09-24.ipynb`.
- `ablation/results_log.csv` — the model-by-lag rows from `notebooks/model_ablation_2026-09-24.ipynb`.
- `alternatives/results_log.csv` — the variable-swap rows from `notebooks/sbvar_alternatives_2026-09-26.ipynb`.
- `eda/<slug>/` — one folder per screened variable, from `python -m eda` or
  `screen.save(...)`: `report.md` (verdict first), `summary.json` (every
  number), `figures/`.

To keep a report the team should see, add it deliberately:

```bash
git add -f reports/eda/<slug>/report.md reports/eda/<slug>/summary.json
```

Backtest results will become one file per deliberate run, so nothing is ever
appended to a file two people might both edit.
