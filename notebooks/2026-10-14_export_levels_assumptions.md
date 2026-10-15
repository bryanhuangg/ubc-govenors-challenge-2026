# Export-level CPI comparison assumptions

- The source is Statistics Canada 12-10-0127-01, vector v1001838700: Export,
  United States, balance-of-payments basis, seasonally adjusted. Levels are
  nominal CAD millions of merchandise exports. Services and real volumes are
  outside this measure. The source download vintage is 2026-10-13T08:34:20Z.
- Keep the frozen common 46-quarter sample, 2015Q1-2026Q2, and original team
  external-path p8 posterior. Four chains each retain 5,000 draws. No new data,
  estimation, prior changes, lag changes or draw filtering enter this batch.
- Q3 remains an unobserved baseline forecast. The intervention begins in Q4.
  Zero Q3 paired differences do not mean the actual Q3 outcomes are known or
  that the underlying Q3 forecast has zero uncertainty.
- Baseline export growth is zero throughout the forecast, so the nominal
  export amount is constant. This is the export extension's conditional
  baseline, not the separate six-variable full-history main forecast.
- Lower the export amount relative to baseline by 5% or 10%, for 2, 4 or 8
  quarters, then restore the amount fully to baseline. The slide uses eight
  quarters, 2026Q4-2028Q3, with restoration in 2028Q4. There is no indefinite
  scenario in this comparison.
- Convert each level path using `100*((X_t/X_(t-1))**4-1)`. Initial annualized
  growth is -18.549375% for the 5% level decline and -34.39% for the 10% decline.
  Growth is zero while the amount stays at its lower level. Restoration has
  positive annualized growth `100*((1/(1-d))**4-1)` for decline fraction `d`.
  This recovery pulse is an assumption and affects later CPI responses.
- The external regressor is contemporaneous export growth, with no export
  equation or export lags. Propagate its difference through each saved
  coefficient draw. Check against original -1 pp results and independently
  convolve the unit response with the complete path, including recovery.
- Add each conditional effect to its own saved baseline forecast draw before
  pooling and calculating absolute CPI medians or intervals. Adding a paired
  effect median to the baseline median is not equivalent. Baseline quantiles
  reproduce the original saved reference summary.
- CPI is headline y/y percentage inflation, Valet STATIC_TOTALCPICHANGE.
  It is neither CPI-trim nor a CPI index. The presentation overlays the three
  absolute forecast medians on one chart, with labels Baseline, -5% and -10%
  and a shaded forecast period. Detailed notebook figures retain the 90%
  pointwise intervals.
- Preserve all 20,000 draws, including 50.935% with unstable dynamics. The
  original posterior precision gate passes. Separately recomputed diagnostics
  for 360 new effect quantities pass with max Rhat 1.004978, minimum bulk ESS
  738.98 and minimum tail ESS 1609.50. Exclude 36 deterministic Q3 zeros from
  these diagnostics. No thresholds or estimation settings changed.
- Forecast through 2028Q4, preserving the original horizon. The eight-quarter
  level recovery happens in the final displayed quarter, so its subsequent
  dynamics are not shown. Exports include price and exchange-rate changes.
  Exogeneity and linear responses are imposed. These scenarios do not identify
  a causal tariff or export-demand shock and do not update the October
  information set beyond the recorded historical sample.

The 2/4/8-quarter comparisons show how the assumed recovery date changes the
response. The 5%/10% comparisons change the growth input through the exact
level conversion, so the smaller level shock is not exactly half the growth
input. No model-selection or alternative posterior claim is made.

Run All replays embedded, hash-checked summaries without raw draws, R or
downloads and writes its own log under `reports/export_levels/`. The public
reading entry point is `tests/backtesting/ideas/etr_tariff_risk/export_levels.py`.
