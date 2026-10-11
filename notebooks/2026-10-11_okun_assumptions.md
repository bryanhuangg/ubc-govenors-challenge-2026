# Assumptions behind the October 11 Okun's law slack check

Covers `2026-10-11_okun_slack_check.ipynb`. It is a separate file from `2026-10-11_assumptions.md` (the
tariff scenarios) because the two batches are independent. The analysis was first run as standalone
scripts outside the repo (the "Okun deep dive", October 11, 2026); this notebook rebuilds it on
`helpers/okun.py` with data fetched live, and reproduces every number in the deep dive.

| Notebook | Role | Sample | Folds |
|---|---|---|---|
| `2026-10-11_okun_slack_check.ipynb` | How much slack the labour market and business survey imply, against the Bank's output gap | fits 2003-2019 (real time 2011Q3-2019) | none |

## Data

All public, fetched live by `okun.load()`; no keys, nothing cached.

- **Output gaps** (Valet, quarterly): `INDINF_OUTGAPMPR_Q` (the MPR's current estimate, every past quarter
  revised), `INDINF_OUTGAPI_Q` (integrated framework), `INDINF_OUTGAPM_Q` (extended multivariate filter),
  `INDINF_OUTGAPR_Q` (real time, what the Bank published at the time, 2011Q3 on), `INDINF_LMI_Q`.
- **Labour Force Survey** (StatCan 14-10-0287-01, Canada, SA, monthly): labour force and unemployment rate for
  15+, 15-24, 25-54 and 55+, and the 15+ population. Vector IDs in `okun.LFS_VECTORS`.
- **Real GDP** (StatCan 36-10-0104-01, `v62305752`, chained 2017 dollars, quarterly).
- **Business Outlook Survey** (Valet, quarterly): share of firms with some or significant capacity pressures
  (`CAPACITYSOME` + `CAPACITYSIGNIF`) and reporting labour shortages (`LABSHORTYES`).
- **CPI-trim** (Valet `CPI_TRIM`, y/y %).

Monthly series are averaged by quarter; an incomplete latest quarter is dropped (the repo's panel convention).
The deep dive's scripts kept a partial 2026Q3; no headline number used it.

## Choices

- **Fitting window 2003-2019.** Pre-pandemic, and long enough to include a full cycle. The real-time fit
  is 2011Q3-2019, all the real-time gap allows. **(matters)**
- **The fixed-u\* fit is shown, not used.** Gap on the 15+ unemployment rate gives u\* 7.2% and a positive gap
  today. It fails a Chow test at 2010 (F about 26, p < 0.001) and out of sample (fit 2003-2012, RMSE 1.52 on
  2013-2019 against 0.78 for the average gap), and its residuals are highly persistent (AR(1) about 0.9).
  **(matters: it is why the headline uses the two checks below)**
- **Headline check 1: real-time gaps.** Today's -1.3% is a real-time estimate, so it is compared with an Okun
  fit on real-time gaps. Interval: the HAC(4) regression's 68% prediction interval for one quarter.
- **Headline check 2: drifting u\*.** Unobserved-components model, gap = level + beta x u, level a random
  walk. Left free, the level variance piles up (0.106, a u\* drift of 0.43 pt a year) and the band is
  uninformative, so it is fixed at 0.01 (`okun.DRIFT_SIGMA2`), a drift of 0.13 pt a year, the 2003-2019
  pace. Other values are reported. The band adds the drift accumulated from 2019Q4 to the gap quarter and
  one quarter's noise. **(matters)**
- **"P(gap above Bank)"** treats each check's 68% interval as plus or minus one standard deviation of a normal.
- **Survey checks**: gap regressed on each BOS balance over 2003-2019, applied to the latest survey (2026Q2).
  Short and coarse; shown as supporting checks without bands.
- **Fixed-age-mix unemployment** (`ur_fix`): age-group rates weighted by their 2003-2019 average shares of
  the labour force (15-24: 0.156, 25-54: 0.671, 55+: 0.172), to check that aging is not what moves u.
- **Inflation test**: CPI-trim four quarters ahead on today's CPI-trim and one slack measure, HAC(4).
  The "Okun" slack measure is the fixed-u\* implied gap; it tests whether unemployment carries the
  information, not whether that fit's level is right.
- **Difference form**: four-quarter change in unemployment on four-quarter log GDP growth, 2003-2019,
  optionally with population growth, which shifts the growth needed to hold unemployment flat.
- **The July 2026 MPR range for 2026Q2 (-1.5% to -0.5%)** is typed into the notebook; Valet does not carry it.

## Findings

- **Slack is about -0.5% to -1%, less than the Bank's -1.3% (2026Q1).** Real-time Okun -0.75% (68% interval
  -1.13% to -0.37%, 93% chance the gap is smaller than -1.3%); drifting u\* -0.69% (-1.30% to -0.08%, 84%);
  BOS labour shortages -0.98% and capacity -0.52% (2026Q2). **(matters)**
- **The Bank's own figure carries about +/-1 pt**: real-time gaps were later revised toward less slack by
  0.85 pt on average (2011-2019) and 0.82 pt (2022-2025); root-mean-square revision 0.95 pt.
- **For unemployment to match -1.3%, u\* would have to be about 5.4% to 5.7%**, against about 6.1% before
  the pandemic.
- **Unemployment-based slack predicts CPI-trim better over the past decade** (2011Q3-2019 R2 0.66 against
  0.11; out of sample 2023-2025 RMSE 0.88 against 1.12), but not over 2003-2019 (0.32 against 0.40).
- **Breakeven growth** for flat unemployment fell from about 4.1% (2024Q2, population growth 3.5%) to about
  1.0% (2026Q2, 0.7%).
