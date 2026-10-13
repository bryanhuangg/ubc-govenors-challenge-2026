# Frozen inputs for the exploratory ETR-path experiment

These files reproduce the audited run without refreshing any source. Each
file's original bytes are recorded in `sha256.json`.

- `team_full_history_panel_with_dates.csv`: original six-variable panel,
  1996Q2–2026Q2, 121 quarters. The date-free counterpart is the R input.
- `matched_six_panel.csv`: the exact six-series subset for 2015Q1–2026Q2,
  46 complete quarters, in the team's structural order.
- `original_observed_etr.csv`: historical US calculated duties divided by
  imports for consumption from Canada ×100. It is not Canada's import tariff.
- `model_input_weighted_etr.csv`: observed ETR with fixed 2024 six-group US
  mirror-trade weights, supplied in the checked weighted-ETR package.
- `fixed_export_weights_2024.csv` and `sector_rates_and_contributions.csv`:
  supplied weight and contribution records. Despite the source filename,
  weights are US imports for consumption from Canada, not Canadian customs
  exports or exports to the world.
- `panel_observed.csv` and `panel_weighted.csv`: the six unchanged macro
  columns plus the corresponding external ETR input; no own ETR equation.
- `path_*.csv`: explicitly specified reference and +1pp paths, ten quarters.

Both ETR series are percentage levels. There is no log/difference/division by
100, pre-2015 fill, variable substitution or incomplete 2026Q3. Six fixed
groups remove between-group composition changes only; within-group mix and
customs-treatment effects remain. No statutory 10% tariff mapping is applied.
No outputs or posterior objects are stored in this directory.
