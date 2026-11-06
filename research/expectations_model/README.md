# Expectations model (owner Yash)

Beaudry, Carter and Lahiri, "The Central Bank's Dilemma: Look Through Supply Shocks or Control Inflation
Expectations?" (IMF WP/26/97, May 2026; NBER w31741). Two parts: the theoretical model solved for Canada, and the
paper's Section 7 residual test (eq. 7.36) run on US and Canadian data. Built October 24, 2026. Feeds the expectations graphs in `../domestic_charts/` through
`../domestic_charts/prep/build_expect_model_data.py`.

## Run order (Python 3.10+, numpy, pandas, statsmodels)

```
python build_data.py   # data/ raw pulls -> out/us_quarterly.csv, out/ca_quarterly.csv
python lkt_model.py    # solves the model (VFI, ~1.5 min) -> out/model.json
python residuals.py    # regressions -> out/residuals.json, out/regressions.txt (full statsmodels output)
python page_data.py    # -> out/page_data.json (the data for the explainer page, which is kept outside the repo)
python bloomberg_test.py   # residual test on Bloomberg consensus and breakevens -> print (saved as out/bloomberg_test.txt)
```

Raw data in `data/` was pulled on October 24, 2026: FRED CSVs (`fred_*.csv`), Bank of Canada Valet JSON (`boc_*.json`:
BOS incl. Q3 2026, CSCE incl. Q3 2026, CPI to September 2026, staff V/U 1993 to 2023 Q2), Statistics Canada WDS
(`statcan.json`: job vacancies 14-10-0371, LFS unemployed and unemployment rate 14-10-0287). To refresh, re-download
those files (URLs are in `build_data.py`'s docstring and the page's Method section).

## Key results

- Model, paper calibration (beta 0.995, mu 1, lambda 0.092, k 2, sigma 0.96 = s.d. of Dec/Dec CPI inflation 1996-2021):
  pivot threshold x ~ 4.3 (paper: "around 4%"). Canada now x ~ 1.0. Policy depends only on x/sigma.
- US replication: Michigan residuals rise through 2021, peak +1.3 to +1.8 in early 2022, negative by 2023.
- Canada firms (BOS 2-year implied mean): residual +0.64 (Q2 2026) and +0.78 (Q3 2026), CPI-trim spec, 2.5 s.d.,
  largest since 2001; +0.70/+0.63 with headline CPI; +0.77/+0.85 fitted pre-2020.
- Canada households (CSCE 1y): in line with headline CPI in Q3 (+0.10). CSCE 5-year: 3.91% in Q3 (3.39% in Q2;
  2019 average 3.8%). Slide 17's "still below 2019" line needs updating.

## Caveats

BOS bins converted to a mean with "above 3%" = 3.5%. BOS shares exclude non-responses (so 45% rather than the
published 44%). JVWS vacancies seasonally adjusted with simple quarter factors, spliced to the staff V/U series at a
ratio of 0.997. The paper does not print its sigma; ours reproduces its threshold.
