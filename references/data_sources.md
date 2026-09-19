# Data sources

Working inventory of series for the forecast and presentation. Everything
below is free and public. Statistics Canada table IDs are "product IDs"
(PIDs); Bank of Canada series come from the Valet API.

Official starting points:

- Bank of Canada Governor's Challenge student resources (lists suggested data
  sources and hosts last year's winning presentation):
  https://www.bankofcanada.ca/research/governors-challenge/student-resources/
- Participant guidelines:
  https://www.bankofcanada.ca/research/governors-challenge/participant-guidelines/
- Bank of Canada Monetary Policy Report (the benchmark forecast to compare against):
  https://www.bankofcanada.ca/publications/mpr/
- Valet API docs: https://www.bankofcanada.ca/valet/docs
- StatCan Web Data Service docs:
  https://www.statcan.gc.ca/en/developers/wds/user-guide

## Core Canadian series

| Block | Series | Source | ID |
|---|---|---|---|
| Inflation | CPI, all-items and components (monthly, NSA) | StatCan | 18-10-0004-01 |
| Inflation | BoC preferred core measures: CPI-trim, CPI-median, CPI-common | StatCan | 18-10-0256-01 |
| Inflation | Core measures (alternative pull) | Valet | `CPI_TRIM`, `CPI_MEDIAN`, `CPI_COMMON` |
| Inflation | Inflation expectations (BOS, CSCE surveys) | Bank of Canada | survey pages, quarterly |
| Activity | Monthly real GDP by industry | StatCan | 36-10-0434-01 |
| Activity | Quarterly GDP, expenditure-based | StatCan | 36-10-0104-01 |
| Activity | Retail trade sales | StatCan | 20-10-0008-01 |
| Activity | Merchandise trade (exports/imports) | StatCan | 12-10-0011-01 |
| Labour | Labour Force Survey: unemployment, employment, participation (SA) | StatCan | 14-10-0287-01 |
| Labour | Average hourly wages by industry | StatCan | 14-10-0063-01 |
| Labour | Job vacancies (SEPH / JVWS) | StatCan | 14-10-0432-01 |
| Housing | Housing starts | StatCan / CMHC | 34-10-0158-01 |
| Housing | MLS Home Price Index | CREA | crea.ca stats |
| Policy | Overnight rate target | Valet | `V39079` |
| Policy | Bank rate, CORRA | Valet | `V39078`, `AVG.INTWO` |
| Financial | GoC 2y / 5y / 10y benchmark yields | Valet | `BD.CDN.2YR.DQ.YLD`, `BD.CDN.5YR.DQ.YLD`, `BD.CDN.10YR.DQ.YLD` |
| Financial | USD/CAD | Valet | `FXUSDCAD` |
| Financial | Commodity price index (BCPI) | Valet | `BCPI` group |

## International / external

| Series | Source | ID |
|---|---|---|
| US CPI | FRED | `CPIAUCSL` |
| US PCE core | FRED | `PCEPILFE` |
| Fed funds rate | FRED | `FEDFUNDS` |
| US real GDP | FRED | `GDPC1` |
| WTI crude | FRED | `DCOILWTICO` |
| US 10y Treasury | FRED | `DGS10` |

## Notes

- The Bank's own MPR forecast tables are the reference case. Our forecast
  should be framed relative to it.
- Verify IDs against the source before relying on them; a few Valet series
  names change over time.
- The IDs used as EDA targets in `src/govchallenge/targets.py` were checked
  against the live APIs on 2026-09-18: Valet `STATIC_TOTALCPICHANGE`,
  `CPI_TRIM`, `CPI_MEDIAN`, `V39079`; StatCan vectors `v65201210` (monthly real
  GDP, 36-10-0434-01), `v62305752` (quarterly real GDP, 36-10-0104-01),
  `v2062815` (unemployment rate, 14-10-0287-01), `v41690973` (CPI all-items,
  18-10-0004-01).
- Watch out for series that are already rates. Valet's `CPI_TRIM` and
  `STATIC_TOTALCPICHANGE` are y/y percentage changes, not indices, so they must
  be differenced rather than grown. `govchallenge.eda` infers this from the
  values and reports it; `--units` overrides it.
- Valet's `FXUSDCAD` only starts in 2017. For a longer USD/CAD history you need
  the retired `IEXE0101` series.
- To do: pull last year's winning presentation from the student resources page
  and note which series they emphasised (this environment could not reach the
  site).
