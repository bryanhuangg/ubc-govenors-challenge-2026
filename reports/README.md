# Reports

Generated output lands here. Everything in this folder except this file is
gitignored, so scratch runs cost nothing and never show up in `git status`.

- `eda/<slug>/` — one folder per screened variable, from `python -m eda` or
  `screen.save(...)`: `report.md` (verdict first), `summary.json` (every
  number), `figures/`.

To keep a report the team should see, add it deliberately:

```bash
git add -f reports/eda/<slug>/report.md reports/eda/<slug>/summary.json
```

Backtest results will move here too, one file per deliberate run, once the
shared `tests/backtesting/results_log.csv` is retired.
