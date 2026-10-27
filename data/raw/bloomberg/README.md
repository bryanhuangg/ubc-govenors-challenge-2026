# Bloomberg terminal data

Snapshots taken from a Bloomberg terminal, one folder per pull date. Nothing in
`src/` or `tests/` reads from here yet; these are inputs for the presentation,
Q&A preparation and one-off analysis.

**Licensed data, not public.** Unlike everything else under `data/raw/`, this
comes from a Bloomberg terminal. Keep the repository private, and do not post
the files or paste them into public places. On slides, cite Bloomberg (and the
underlying source, e.g. ECFC consensus or WIRP) for any number taken from here.

## 2026-10-26

33 CSVs in eight topic folders, pulled on October 26, 2026, two days before the
October 28 decision. `00_index/` describes the rest:

- `data_catalog.csv`: every file with its Bloomberg function or ticker,
  frequency, coverage, units, and which slides or teammates use it.
- `key_findings_and_caveats.csv`: findings, counterarguments, corrections to the
  October 16 deck, and caveats, each linked to its source file.

| Folder | What is in it |
|---|---|
| `01_boc_policy_expectations/` | OIS-implied BoC path by pricing date, peer central bank paths and next-meeting odds (WIRP), all 32 economist calls for October 28 (ECOD), Bloomberg rate survey, C.D. Howe shadow council, OIS surprise history |
| `02_inflation_expectations/` | Consensus CPI forecast history by target year (ECPICA), a constructed 12-month-ahead series, 10-year breakeven 2015 to 2026, expectations snapshot |
| `03_inflation_and_labour_actuals/` | September 2026 CPI headline, core and contributions; labour market changes |
| `04_canada_forecasts/` | Consensus for Canada (yearly and quarterly), individual bank forecasts, BoC/OECD/IMF official forecasts, Bloomberg economist survey (ECFC) |
| `05_global_forecasts/` | US, euro area and China consensus and official forecasts, long format |
| `06_oil_and_energy/` | Brent and WTI futures curves, analyst vs futures energy forecasts, WCS minus WTI (daily, monthly average, month-end) |
| `07_fx/` | G10 FX forecasts vs forwards, including USD/CAD |
| `08_calendar_and_news/` | Canadian release calendar to November 16, BoC headlines and a news digest tagged by stance |

## Caveats

- **Transcribed, not downloaded.** The terminal's Excel download limit was
  reached, so values were transcribed from screen photos and checked against
  Bloomberg's summary statistics where shown. Spot-check a number against the
  terminal before it goes on a slide.
- **Snapshots.** Market pricing (WIRP, futures, forwards) is as of the pricing
  date in the file name; cite that date. Consensus composites mix submission
  dates, so some forecasts predate the latest oil move.
- **Derived series.** `consensus_cpi_12m_ahead_*.csv` weights the current-year
  and next-year consensus by months remaining. It is an approximation, not a
  published series.
- **Standard series.** For CPI, LFS, GDP and the policy rate, use StatCan, Valet
  or FRED through `helpers/`; they are the source of record and can be refreshed.
  Use this folder for what those sources lack: market pricing, consensus and
  forecasts.
- The news files hold headlines and short quotes for Q&A preparation, not
  full articles.
