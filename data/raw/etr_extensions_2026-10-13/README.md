# Frozen inputs for the ETR-innovation and US-export-growth extensions

See `data_sources.csv` for each provider, series/vector, units and source URL,
and `source_metadata.json` for retrieval vintages and source archive hashes.
These are copied, audited inputs. Nothing downloads or refreshes when a
notebook is replayed or an explicit estimator run is prepared.

The six macro columns and matched/full-history controls come unchanged from
the sibling `etr_tariff_risk_2026-10-13` directory. Both seven-variable R
inputs use the same 46 quarters, 2015Q1–2026Q2, in the primary recursive order.
ETR remains in percentage-point levels. Fixed weighting uses the checked
2024 six-group US mirror-import measure, not the incomplete strict HS2 series.

The export input uses StatCan 12-10-0127-01, v1001838700: Export, United States,
Balance of payments, Seasonally adjusted. The level is nominal CAD millions.
Annualized quarterly growth is `100*((X_t/X_(t-1))**4-1)`. The full source
series begins in 1997Q1; its first growth value is undefined. The modelling
window begins in 2015Q1, using the observed 2014Q4 level. No model-window value
is filled. Exports exclude services. The monthly/quarterly reconciliation is
an independent rounding check, not a separate estimator input.

Reference export growth is zero. Persistent and temporary paths lower it by
1 pp for ten quarters or only the first quarter. They do not equate to a 1%
quarterly export-level decline or a tariff rate. No partial 2026Q3 is used.
All CSV bytes are recorded in `sha256.json`. Outputs stay under `reports/`.
