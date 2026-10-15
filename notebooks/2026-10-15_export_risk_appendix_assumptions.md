# Export-risk presentation and ETR appendix assumptions

This batch collects existing posterior evidence. It adds no data refresh,
estimation, draw filtering or changed computational thresholds. The executed
`2026-10-15_export_risk_and_ETR_appendix.ipynb` covers both main-slide options
and one appendix page. CPI is the selected main outcome and GDP appears in
the appendix. Run All replays embedded, hash-checked summaries
and writes its own log under `reports/risk_appendix/`.

## Export scenarios

- Canadian nominal merchandise exports to the United States, in CAD millions,
  seasonally adjusted, balance-of-payments basis. StatCan 12-10-0127-01,
  v1001838700. Services are excluded.
- Original p8 SBVAR-X posterior, six endogenous macro equations and one
  contemporaneous external export-growth regressor. No export equation or
  export lags. Sample: 46 quarters, 2015Q1-2026Q2. All 20,000 draws remain,
  including 50.935% with dynamically unstable coefficients.
- Q3 is an uncertain unobserved baseline forecast. All interventions start
  in Q4. Baseline assumes zero nominal export growth. It differs from the
  oil extension and original full-history six-variable forecast baselines.
- Export amounts fall 5% or 10% below baseline for 2, 4 or 8 quarters,
  then recover fully. Main slides use 2026Q4-2028Q3, recovering in 2028Q4.
- Annualized growth is `100*((X[t]/X[t-1])**4-1)`. A 5% amount drop gives
  -18.549375% growth on entry and +22.7737663155% on full recovery. The 10%
  case gives -34.39% and +52.4157902759%. Growth is zero while the amount
  stays lower. The model has no separate continuing level-gap input.
- Add each effect to its matching reference draw before pooling quantiles.
  Original baseline and all previous CPI/GDP slide forecasts reproduce.
  Paired-effect medians can differ from differences of absolute medians.
- Main axes show absolute CPI y/y inflation and annualized q/q real GDP
  growth, in percent. Appendix effects use pp, except USD/CAD in 100 log
  units and the export amount gap in percent. Intervals are pointwise.
- Retain the earlier finite -10 pp annualized-growth alternative in the
  notebook. Growth returns to zero after 2/4/8 quarters, leaving the
  accumulated amount loss. It is separate from main amount scenarios.
  No indefinite scenario enters the new comparison.
- Existing derived-effect gate: max Rhat 1.004978, min bulk ESS 738.98,
  min tail ESS 1609.50. Passing precision checks does not establish dynamic
  stability, exogenous export demand or causal tariff effects.

## ETR innovations

- ETR is US calculated duties divided by imports for consumption from
  Canada, times 100. Fixed weighting uses 2024 shares of six product groups,
  reducing between-group composition changes only.
- Seven endogenous variables: BCPI_GROWTH, ETR, USDCAD, GDP_GROWTH, UNEMP,
  CPI_TOTAL, POLICY_RATE. Primary p2. ETR stays in percent levels.
- Normalize each IRF draw to +1 pp ETR at h0 before summarizing. Future
  innovations are zero. This is not a permanent external ETR path or a
  calibrated tariff-to-export elasticity.
- Primary ETR own-lag prior mean is one. The p2 alternative changes it to
  zero on identical level data. This neither differences ETR nor enforces
  stable dynamics. p1/p4 and three recursive orderings are prespecified.
  No specification is selected by the response sign.
- Notebook retains both measurements and all nine order/lag combinations
  for five macro outcomes through h16. PPTX shows both measurements for
  all five primary macro responses on one page, alongside baseline/-5%/-10%
  export GDP forecasts. Prior and lag checks remain in the notebook.
  Dashed 5th/95th-percentile bounds match notebook 90% shading.
- All 20 final computational gates pass. Four weighted configurations
  needed the previously authorized one-time 5,000-burn/20,000-retained
  follow-up per chain. Primary p2 retains 1,000/5,000. Initial failures
  and all unstable draws remain. No new retries enter this batch.
- Broad intervals and the unexpected negative unemployment median remain
  visible. ETR and export effects must not be added as independent losses.
  These results do not independently establish a policy-rate decision.

## Presentation

The presentation uses the supplied oil-slide layout and Verdana Bold for
chart axes, ticks and legends. Other slide text uses Verdana. This formatting
update does not change any forecast, posterior draw or scenario path.

The CPI main slide and appendix export GDP panel display only
through 2028Q2. The main sidebars say "Initial impact: 2026Q4", with a vertical
marker on that quarter. This changes only presentation. The eight-quarter
shock, 2028Q4 recovery, complete ten-quarter evidence and detailed notebook
interval plots remain. CPI is the selected main slide; GDP is in the appendix.

The editable deck has one CPI main slide followed by one appendix
slide. A separate appendix-only file contains exactly one slide.
`slides/build_export_appendix.mjs` uses literal values exposed by
the public `risk_appendix.py` reader from this notebook's evidence. The R
estimators remain unchanged. The PPTX is a separate local deliverable.
Generated PDF/preview files are not hand-committed into `slides/output/`.
