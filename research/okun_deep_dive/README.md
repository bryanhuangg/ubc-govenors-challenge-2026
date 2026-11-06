# Okun deep dive (owner Yash)

Robustness tests for the Okun's law slack check, and the growth form behind the "growth that holds unemployment
steady" line. Scripts written October 11, 2026, refreshed October 31 (`okun5.py`) after the October MPR. The repo's
`src/helpers/okun.py` and `notebooks/2026-10-11_okun_slack_check.ipynb` rebuild the level-form checks as a library;
these are the original scripts whose printed output the slides and briefing quote.

Run from this folder, in order (pandas, numpy, scipy, statsmodels):

```
python okun.py  > results_part1.txt   # builds okun_panel.csv, then the baseline and its tests
python okun2.py > results_part2.txt   # revisions, real-time fit, drifting u*, growth form, wedge.csv
python okun3.py > results_part3.txt   # BOS-implied gaps, Phillips-curve test of each slack measure
python okun4.py > results_part4.txt   # uncertainty bands
python okun5.py > results_part5.txt   # the checks evaluated at 2026 Q3 with the Bank's October 31 gap vintage
```

| Script | What it does |
|---|---|
| `okun.py` | Baseline (gap on unemployment, 2003 to 2019), HAC standard errors, prediction intervals, block-bootstrap u*, reverse and geometric-mean regressions, training-window sensitivity, Chow test at 2010, out-of-sample test, core-age, age-fixed and LMI versions, other Bank gap measures, real-time gaps, trend u*, difference form. Writes `okun_panel.csv`. |
| `okun2.py` | Revisions (current vs real-time gap), real-time regression, time-varying u* (unobserved components), **growth form with working-age population growth**, per-capita form, wedge series (`wedge.csv`). |
| `okun3.py` | Output gap implied by the Business Outlook Survey (capacity, labour shortages) and a Phillips-curve test of which slack measure predicts CPI-trim a year ahead. |
| `okun4.py` | Uncertainty bands: drifting u* with fixed drift variance, real-time prediction interval, revision dispersion. |
| `okun5.py` | October 31 refresh: the same regressions evaluated at 2026 Q3 (Q3 unemployment, Q3 BOS, current-vintage gaps). Source of the slack appendix graph. |

## Growth that holds unemployment steady

`okun2.py`, "DIFF FORM with pop growth": four-quarter change in unemployment = 0.09 − 0.372 × GDP growth + 0.41 ×
working-age population growth, quarterly, 2003 to 2019, Newey–West standard errors, R² 0.82. Unemployment is steady
when growth = (0.09 + 0.41 × population growth) / 0.372: 4.1% in 2024 Q2, 1.0% in 2026 Q2. The population coefficient
is imprecise (s.e. 0.32), but the per-capita form fits as well (R² 0.82; steady at about 0.4% per-capita growth).
Without population the plain growth form misses 2024 entirely. The series for the graph is written by
`../domestic_charts/prep/build_speed_limit.py`, the same OLS fit.

## Data

| File | Source |
|---|---|
| `lfs_age.csv` | StatCan 14-10-0287-01, LFS by age, monthly, seasonally adjusted (WDS) |
| `gaps.csv` | Valet `INDINF_OUTGAPMPR_Q`, `_OUTGAPI_Q`, `_OUTGAPM_Q`, `_OUTGAPR_Q`, `INDINF_LMI_Q` (October 11 pull) |
| `gaps_2026oct.json` | The same gaps, October 31 pull (2026 Q2 now −0.9) |
| `bos.json`, `bos_2026q3.json` | Valet group BOS (Business Outlook Survey), to Q2 and to Q3 2026 |
| `core.json` | Valet CPI-trim and related core measures |
| real GDP, LFS 15+ population | `../productivity_eda/data/raw/` |
| `okun_panel.csv`, `wedge.csv` | written by `okun.py` and `okun2.py`; committed because later scripts read them |

Rerunning reproduces `results_part1.txt` to `results_part5.txt` exactly (checked November 5, 2026); the two CSVs
change only in the last floating-point digit.
