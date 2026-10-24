# Assumptions behind the respecified SBVARs (2026-10-24)

`2026-10-24_sbvar_respecified.ipynb`: three alternatives to the final SBVAR (`2026-10-06_sbvar_cpi_total.ipynb`),
each with the US policy rate and the CAD moved after inflation, judged against the final model. Writes to
`reports/sbvar_respecified/`.

| Model | Structural order | Variables |
|---|---|---|
| Final | BCPI growth, USD/CAD, GDP growth, unemployment, CPI total, policy rate | 6 |
| M1 | BCPI growth, US policy rate, GDP growth, unemployment, CPI total, USD/CAD, inflation expectations, policy rate | 8 |
| M2 | BCPI growth, US policy rate, GDP growth, unemployment, CPI total, USD/CAD, policy rate | 7 |
| M3 | policy rate, BCPI growth, US policy rate, GDP growth, unemployment, CPI total, USD/CAD | 7 |

All four: 1996Q2-2026Q2 (121 quarters, one common sample), eight lags, recursive identification, bsvars defaults
otherwise (standardised inside the window, hierarchical shrinkage). Full sample: 5000 draws after 1000, seed 1.
Backtest: 1000 draws after 500.

## Code

- `helpers.data.us_policy_rate()` and panel series `US_POLICY_RATE`: FRED `DFEDTAR` to 15 Dec 2008, then the
  midpoint of `DFEDTARL`/`DFEDTARU`, monthly average of daily values, quarterly average in the panel. Cached and
  committed as `data/raw/us_policy_rate.csv`; the keyless FRED endpoint is used when there is no API key.
- `bsvars_fit.R` writes `stability.csv` on every fit: the largest eigenvalue modulus of each posterior draw's
  companion matrix (`RFitResult.stability`). Computed after the forecast simulation, so seeded forecasts are
  unchanged (checked on the final spec).

## Choices

- **US policy rate: Fed funds target, random-walk prior.** The midpoint of the range, not the upper bound or the
  effective rate. It sits at 0.125 from 2009 to 2015 and 2020 to 2022: the zero lower bound is not modelled.
- **Inflation expectations: consensus, mean prior.** `INFEXP_CONSENSUS` (Valet `INDINF_EXPECTTWOTHREE_Q`, the
  consensus CPI forecast two to three years ahead). "Mean prior" is bsvars' `stationary` flag: own lags centred
  on zero after standardising, so the prior pulls it back to its window mean. The series is rounded to 0.1 and
  close to 2.0 throughout; the earlier ordering ablation found it helped one to two quarters out and hurt beyond.
- **USD/CAD after CPI total** in all three, so the CAD reacts to domestic news within the quarter, and in M1 and M2
  the Bank still reacts to it. M3 puts the policy rate first: nothing constrains the policy rate within the
  quarter except its own shock, and everything can react to it on impact.
- **Same sample for every model.** Consensus expectations start in 1995 and the Fed series in 1982, so the binding
  start is still the policy rate in 1996Q2; M1 loses nothing.
- **Backtest as in the final notebook.** 74 origins 2006Q1-2024Q1, 40-quarter rolling window, horizons 1-8, CPI
  total. No-change and AR(4) shown for reference; Diebold-Mariano of each model against the final model.
- **Inflation forecast comparison** on the full-sample fits, against the July 2026 MPR quarterly table.
- **US shock** identified recursively, scaled to +25 bp on impact. Section 5 was added after the main run and
  executed separately on the same setup and fits (seed 1), so its outputs match a full run.

## Findings

- **No alternative beats the final model** in the backtest. All are 1-2% better one to two quarters out and worse
  beyond (M2 3-8%, M3 up to 12%, M1 up to 21%); no DM p-value against the final model is below 0.05.
- **Expectations hurt again** (M1), as in the 2026-10-05 ordering ablation.
- **Higher inflation paths:** CPI total in 2027Q4 is 2.71% (final), 3.11% (M1), 3.03% (M2), 2.84% (M3); BoC 2.0%.
- **Stronger policy effect** with the US rate in: trough -0.11 to -0.13 pp per +25 bp in M1 and M2, against -0.07
  in the final model. Policy rate first (M3) gives a band that includes zero throughout.
- **US shock:** the Bank's rate follows a +25 bp Fed surprise by about 0.21 pp within a year; CPI falls about
  0.1 pp after two years. The CAD strengthens on impact, so the shock mixes Fed policy with global demand.
- **Stability:** 67-80% of draws stable in the alternatives, 88% in the final model.
- **Stationarity:** both new series are borderline in levels (ADF and KPSS disagree), consistent with the priors chosen.

## CPI-trim versions (`2026-10-24_sbvar_respecified_trim.ipynb`)

Writes to `reports/sbvar_respecified_trim/`. Each model refitted with CPI-trim in the CPI slot (mean prior),
everything else unchanged; no backtest. Two figures per model: total and trim forecasts eight quarters ahead,
each from its own version, and total and trim inflation if the policy rate is held at 2.25% (2026Q2) or set to
2.50% from 2026Q3. The paths are imposed with policy shocks via `helpers.scenarios.impose` (median responses),
as in the policy-paths notebook.

- **Trim near target and drifting up:** 1.9% in 2026Q3 in every model, 2.3% (M1), 2.7% (M2), 2.6% (M3) by 2028Q2.
  Total stays between 2.7 and 3.3%.
- **Hike minus hold, two years out:** CPI total -0.14 (M1), -0.19 (M2), -0.20 pp (M3); CPI-trim -0.09, -0.12,
  -0.03 pp. Trim barely responds in M3.
- **Holding at 2.25% is looser** than the models' own policy paths: on hold, M1 and M2 put CPI total above their
  unconditional forecasts.

## Not done

- No lag ablation for the new models; eight lags carried over from the final model.
- No comparison against the Bank's MPR projections since 2023 (section 4 of the final notebook).
- Unstable posterior draws are kept, as in the final model; the median forecast is reported because a few
  explosive draws distort the mean.
- No sign-restricted US monetary shock (`bsvarSIGNs` is installed but unused).
- Revised data throughout.
