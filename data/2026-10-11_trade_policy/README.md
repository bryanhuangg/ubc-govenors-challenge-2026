# Trade and policy inputs, 11 October 2026

Frozen, model-ready numerical inputs for the two dated trade-policy notebooks.
These are transformed snapshots, not copies of the original download archives.
They are deliberately committed so results use one vintage without internet.
Local Git attributes preserve LF endings for CSV/JSON so the byte hashes
remain valid on Windows, macOS and Linux. Refresh these files with LF endings.

- `macro_panel.csv`: the team's seven named series, using the existing
  `helpers.panel` source IDs and transforms. Common sample 1996Q2–2026Q2,
  121 quarters. No ETR column is included in the model.
- `Q3_observed_anchors.csv`: complete-quarter BCPI growth, USD/CAD,
  unemployment and policy rate. GDP and CPI are deliberately absent.
- `census_hs2_periods.csv`: imports for consumption and calculated duties
  by HS chapter, United States imports from Canada, USD, not seasonally
  adjusted. Six full quarters and **July–August only**, not a full Q3.
- `manifest.json`: retrieval date, source IDs, transformations, Census
  record fields, source archive links and SHA-256 hashes of these CSVs.

## Definitions and updates

ETR is 100 times calculated duties divided by the same-basis import value.
It is neither a statutory rate nor a measure of Canada's import taxes.
Imports for consumption include inputs and capital goods: the phrase does
not mean the consumer-goods product category. Quarter totals are differences
of quarter-end YTD amounts. July–August sums monthly amounts and reconciles
chapter by chapter to August YTD minus June YTD.

The macro snapshot was retrieved from official endpoints on 11 October.
It uses the team's conventions but is not the exact data vintage behind
the original policy-path notebook. Do not label a vintage difference as a
change caused by the new scenario method.

To refresh, create a new dated snapshot, use `helpers.panel` for the same
series and transformations, and retain only complete quarterly aggregates.
For trade, use the Census archives and field definitions in the manifest,
reconcile YTD against monthly totals, and regenerate the hashes. Do not
overwrite this frozen run or silently add a partial quarter to the panel.
The policy notebook uses partial Q3 information only as explicitly labelled
conditioning information; unknown GDP/CPI remain model nowcasts.
