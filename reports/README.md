# Reports

Generated output lands here. Everything in this folder except this file is
gitignored, so scratch runs cost nothing and never show up in `git status`.

- `backtesting/results_log.csv` — every backtest run appends rows here unless
  given another `log_path`.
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
- `tariff_shock/` — `notebooks/2026-10-11_sbvar_tariff_scenarios.ipynb`: de-escalation, current
  regime and escalation of US tariffs through TPU, the Bank's July 2025 scenario and the ETR in the
  SBVAR, on both ETR measures: inputs, deviations, shocks needed, red-flag checks and scenario weights.
- `triggers/` — `notebooks/2026-10-12_sbvar_triggers.ipynb`: historical frequency and SBVAR probability of
  four triggers (expectations, oil, tariffs, growth), each trigger's effect and every combination.
- `sbvar_respecified/` — `notebooks/2026-10-24_sbvar_respecified.ipynb`: three respecified SBVARs
  (US policy rate, CAD after inflation, consensus expectations, policy rate first) against the final
  model: backtest errors, RMSE and DM tests, inflation forecasts and the CPI response to a policy shock.
- `sbvar_respecified_trim/` — `notebooks/2026-10-24_sbvar_respecified_trim.ipynb`: the three respecified
  models with CPI-trim in place of CPI total: total and trim forecasts, and hold against a 25 bp hike, per model.
- `final_model_q3/` — `notebooks/2026-10-28_sbvar_cpi_total_Q3.ipynb`: the final model and its CPI-trim
  twin on data to 2026Q3: total and trim forecasts, cut/hold/hike today, hike today or wait, and GDP responses.
- `final_model_q3_policyfirst/` — `notebooks/2026-10-28_sbvar_cpi_total_Q3_policyfirst.ipynb`: the same outputs with
  the policy rate ordered first.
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
