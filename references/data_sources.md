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
| Financial | Commodity price index (BCPI), monthly total and energy | Valet | `M.BCPI`, `M.ENER` (group `BCPI_MONTHLY`; `BCPI` alone is not a series) |
| Financial | Canadian effective exchange rate, nominal / real, monthly | Valet | `CEER_BROADNM`, `CEER_BROADM` (group `CEER`, 1999 onward) |
| Financial | USD/CAD monthly average, 2017 onward / 1950-2017 | Valet / StatCan | `FXMUSDCAD` / `v37426` (10-10-0009-01) |
| Activity | Output gap, Bank of Canada estimates (quarterly, 1981 onward) | Valet | `INDINF_OUTGAPMPR_Q` (current MPR), `INDINF_OUTGAPI_Q` (integrated framework), `INDINF_OUTGAPM_Q` (extended multivariate filter) |
| Policy | Bank rate, monthly, 1943 onward (= overnight target + 25 bp since Feb 1996) | StatCan | `v122530` (10-10-0122-01) |
| Benchmark | MPR projection tables, per publication | Valet | `MPR_<yyyy>M<mm>_SQP_CAN_CPI_YOY`, `..._CORE_YOY`; the raw material for `data/raw/boc_mpr_forecasts.csv` |

## Candidate screening sources (2026-10-03)

The live inventory is `tests/eda/candidates.csv` (owner, purpose, source and
ID per series); the IDs below were resolved against the APIs that day.

| Block | Series | Source | ID |
|---|---|---|---|
| Activity | Output gap, historical MPR estimates as published at the time (2011Q3 onward) | Valet | `INDINF_OUTGAPR_Q` |
| Trade | Foreign demand for non-commodity exports: FAM-IO and GRACE (2007 = 100, 1992 onward) | Valet | `INDINF_FAM_WIOD_Q`, `INDINF_GRACE_Q` |
| Financial | GoC long-term benchmark yield; marketable bond average yields 1-3y and over 10y (daily, 2001 onward) | Valet | `BD.CDN.LONG.DQ.YLD`, `CDN.AVG.1YTO3Y.AVG`, `CDN.AVG.OVER.10.AVG` |
| Labour | Bank wage measures, y/y: SEPH, LFS, LFS-Micro, wage-common, unit labour cost total economy | Valet | `INDINF_SEPHWC_M`, `INDINF_LFSWC_M`, `INDINF_LFSMICRO_M`, `INDINF_WC_Q` (ends 2024Q3), `INDINF_ULCTE_Q` |
| Labour | Labour market indicator (2003 onward) | Valet | `INDINF_LMI_Q` |
| Labour | BOS labour shortages (% firms, 1997Q3) and intensity (balance, 2001) | Valet | `INDINF_SLSALLSEC_Q`, `INDINF_BOS_LSI_Q` |
| Labour | BOS future employment, double-weighted balance (2017 onward only; the long national series is on the BOS data page, not Valet) | Valet | `BOS_EMPLOYMENT_MAGNITUDE` |
| Labour | LFS: participation rate, prime-age employment rate, labour force level; Ontario and Quebec unemployment (SA) | StatCan 14-10-0287-01 | `v2062816`, `v2062952`, `v2062810`; `v2063949`, `v2063760` |
| Labour | LFS by age (SA): labour force 15-24, 25-54, 55+; unemployment rate 15-24, 25-54, 55+; population 15+ | StatCan 14-10-0287-01 | `v2062837`, `v2062945`, `v2062972`; `v2062842`, `v2062950`, `v2062977`; `v2062809` (used by `helpers.okun`) |
| Labour | BOS capacity pressures, some and significant (% firms) and labour shortages (% firms), quarterly | Valet | `CAPACITYSOME`, `CAPACITYSIGNIF`, `LABSHORTYES` (used by `helpers.okun`) |
| Labour | Average hourly wage, all employees (NSA, 1997) | StatCan 14-10-0063-01 | `v2132579` |
| Labour | SEPH average weekly earnings, industrial aggregate (SA, 2001) | StatCan 14-10-0223-01 | `v1544290282` |
| Labour | Unit labour cost, business sector (index, SA, 1981) | StatCan 36-10-0206-01 | `v1409159` |
| Labour | Job vacancies and vacancy rate (SA monthly, 2015 onward) | StatCan 14-10-0432-01 | `v1481212145`, `v1481212147` |
| Labour | Share unemployed 27 weeks or more (SA) | StatCan 14-10-0342-01 | `v1078668606` |
| Labour | EI regular beneficiaries (SA, 1997) | StatCan 14-10-0011-01 | `v64549350` |
| Labour | Manufacturing employment (SA) | StatCan 14-10-0355-01 | `v2057609` |
| Labour | Population, quarterly | StatCan 17-10-0009-01 | `v1` |
| Housing | New housing price index, total (monthly, 1981); quarterly y/y on Valet | StatCan 18-10-0205-01 / Valet | `v111955442` / `INDINF_NHPI_Q` |
| Housing | New condominium apartment price index, 9-CMA composite (quarterly, 2017) | StatCan 18-10-0273-01 | `v1353834718` |
| Prices | Industrial product price index, total (monthly, 1956) | StatCan 18-10-0265-01 | `v1230995983` |
| Prices | Producer prices, manufacturing: total (q/q growth, ends 2022) and domestic (index) | FRED (OECD) | `CANPIEAMP01GPQ`, `CANPPDMMINMEI` |
| Expectations | Bond-implied inflation expectations (1991); Consensus 2-3 year CPI forecast (1993) | Valet | `INDINF_INFEXP_BOND_Q`, `INDINF_EXPECTTWOTHREE_Q` |
| Supply | Global Supply Chain Pressure Index (monthly, 1998) | NY Fed Excel, cached as `data/raw/gscpi.csv` | `helpers.data.gscpi()` |
| Oil | Brent spot, monthly average (1987) | EIA Excel, cached as `data/raw/brent_monthly.csv` | `helpers.data.brent()` |
| Fuel | Retail pump prices, regular gasoline and diesel at self-service stations, cents per litre (monthly, 1990): mean of 13 cities, since table 18-10-0001-01 has no national diesel price and a national gasoline price only from 2006 | StatCan | `helpers.data.pump_price("gasoline" \| "diesel")` |
| Trade | Trade policy uncertainty, Caldara et al. (monthly, 1960) | `matteoiacoviello.com/tpu_files/tpu_web_latest.xlsx`, cached as `data/raw/tpu_monthly.csv` | `helpers.data.tpu()`; panel `TPU` |
| Trade | Realised US effective tariff rate on Canadian goods, duties / imports (quarterly, 2015Q1) | US Census IMDB, the tariff workstream's calculation, saved as `data/raw/etr_realised_quarterly.csv` | read in the tariff notebook |
| Trade | Bank of Canada US effective tariff rate on Canadian goods, one value per MPR (2025 onward) | BoC MPR tariff assumptions, saved as `data/raw/boc_etr_vintages.csv` | read in the tariff notebook |

## International / external

| Series | Source | ID |
|---|---|---|
| US CPI | FRED | `CPIAUCSL` |
| US PCE core | FRED | `PCEPILFE` |
| Fed funds rate | FRED | `FEDFUNDS` |
| Fed funds target rate (1982) | FRED `DFEDTAR`, then midpoint of `DFEDTARL`/`DFEDTARU` from Dec 2008; cached as `data/raw/us_policy_rate.csv` | `helpers.data.us_policy_rate()`, panel `US_POLICY_RATE` |
| US real GDP | FRED | `GDPC1` |
| WTI crude | FRED | `DCOILWTICO` |
| US 10y Treasury | FRED | `DGS10` |

## Bloomberg terminal snapshots (licensed, not public)

The one exception to "free and public" above. Snapshots pulled from a Bloomberg
terminal are committed under `data/raw/bloomberg/<date>/`; that folder's
README lists the files, their Bloomberg functions and the caveats (values
were transcribed from screens on 2026-10-26). Keep the repository private,
and cite Bloomberg on any slide that uses them.

| Block | Series | Source | ID |
|---|---|---|---|
| Policy | Market-implied BoC path and peer central bank odds | Bloomberg | `WIRP`, CA-OIS |
| Policy | Economist calls for the next BoC decision | Bloomberg | `ECOD` |
| Expectations | Consensus CPI forecasts by target year; 10-year breakeven | Bloomberg | `ECPICA <yy> Index`, `CDGGBE10 Index` |
| Forecasts | Consensus, bank and official forecasts for Canada, US, euro area, China | Bloomberg | `ECFC` |
| Energy | Brent and WTI futures curves; analyst energy forecasts; WCS minus WTI | Bloomberg | `CO1 Comdty CT`, `CL1 Comdty CT`, `CPFC`, `WCSIM1 MRXI Index` |
| FX | G10 FX forecasts vs forwards | Bloomberg | `FXFC` |
| Calendar | Canadian releases with consensus, actual and prior | Bloomberg | `ECO` |

## Notes

- The Bank's own MPR forecast tables are the reference case. Our forecast
  should be framed relative to it.
- Verify IDs against the source before relying on them; a few Valet series
  names change over time.
- The IDs used as EDA targets in `src/helpers/targets.py` were checked
  against the live APIs on 2026-09-18: Valet `STATIC_TOTALCPICHANGE`,
  `CPI_TRIM`, `CPI_MEDIAN`, `V39079`; StatCan vectors `v65201210` (monthly real
  GDP, 36-10-0434-01), `v62305752` (quarterly real GDP, 36-10-0104-01),
  `v2062815` (unemployment rate, 14-10-0287-01), `v41690973` (CPI all-items,
  18-10-0004-01).
- Watch out for series that are already rates. Valet's `CPI_TRIM` and
  `STATIC_TOTALCPICHANGE` are y/y percentage changes, not indices, so they must
  be differenced rather than grown. `python -m eda` infers this from the
  values and reports it; `--units` overrides it.
- Valet's `FXUSDCAD` only starts in 2017. For a longer USD/CAD history use
  StatCan `v37426` (monthly average to April 2017) or the retired daily
  `IEXE0101` (2007-2017 on Valet). `helpers/panel.py` splices `v37426` with
  `FXMUSDCAD`.
- The IDs added on 2026-09-24 for the SBVAR panel (`M.BCPI`, `M.ENER`,
  `CEER_BROADNM`, `CEER_BROADM`, `FXMUSDCAD`, `INDINF_OUTGAPMPR_Q`,
  `BD.CDN.{2,10}YR.DQ.YLD`, `v122530`, `v37426`) were checked
  against the live APIs that day; spans are printed by
  `notebooks/2026-09-24_sbvar.ipynb`.
- Valet's `INDINF_*` family ("indicators of capacity and inflation pressures")
  also has quarterly CPI-trim/median (`INDINF_CPI_TRIM_Q`) back to 1993 and the
  BCPI as y/y changes (`INDINF_CPITOT_M`).
- To do: pull last year's winning presentation from the student resources page
  and note which series they emphasised (this environment could not reach the
  site).
