# Assumptions behind the final SBVAR with data to 2026Q3 (2026-10-28)

`2026-10-28_sbvar_cpi_total_Q3.ipynb`: the final model of `2026-10-06_sbvar_cpi_total.ipynb`, unchanged, re-estimated
on data to 2026Q3, with a CPI-trim twin for the core forecast. Writes to `reports/final_model_q3/`.

| Model | Structural order | Mean prior (own lags centred on 0) |
|---|---|---|
| CPI total (final) | BCPI growth, USD/CAD, GDP growth, unemployment, CPI total, policy rate | BCPI growth, GDP growth, unemployment, CPI total |
| CPI-trim twin | the same with CPI-trim in the CPI slot | the same with CPI-trim |

Both: 1996Q2-2026Q3 (122 quarters, one common sample), eight lags, recursive identification, 5000 draws after
1000, seed 1, horizon ten, impulse responses to sixteen quarters. No backtest.

## Choices

- **2026Q3 GDP growth is the Bank's October 2026 MPR estimate, 2.0% annualised** (`MPR_2026M10_SQP_CAN_GDP_QOQ`),
  because StatCan publishes 2026Q3 GDP about November 27. The notebook fills the value only while StatCan's is
  missing, so a rerun after the release uses the actual. All other 2026Q3 values are observed.
- **Today's decision is the first forecast quarter, 2026Q4.** The panel's Q4 policy rate does not exist yet (the
  quarter is incomplete), so the Bank's October 28 move is not data; it enters only as an imposed path.
- **A move "today" sets the 2026Q4 rate to the new level.** The panel uses quarterly averages, so with the move
  on October 28 the true Q4 average would be about two-thirds of the way to the new level. Treating the full
  25 bp as in force for the quarter slightly overstates the first quarter's tightening; the effect on inflation in
  that quarter is zero anyway (CPI is ordered before the policy rate).
- **Paths are imposed, not one-off surprises.** As in `2026-10-11_sbvar_policy_paths.ipynb` and the respecified
  trim notebook: `helpers.scenarios.impose` solves the policy shocks that hold the rate on the path, quarter by
  quarter, using median impulse responses, and adds their effects to the unconditional median forecast. The
  paths are surprises to the model, so the Lucas critique applies. The largest shock needed is about 1.6 sd.
- **Hold means 2.25% for eight quarters,** the 2026Q3 level, not the Bank's actual October 28 decision (which
  corresponds to the "hike 25 bp today" path).
- **GDP impulse responses** come from the CPI-total model: a policy shock scaled to +25 bp on impact and a CPI
  total shock of one standard deviation (+0.56 pp). Bands are 68%; the bridge reports no wider band for IRFs.
- **Benchmark is the October 2026 MPR**, not July: its quarterly CPI table runs to 2026Q4 and then gives
  fourth-quarter values for 2027 and 2028.

## Policy rate first

`2026-10-28_sbvar_cpi_total_Q3_policyfirst.ipynb`: the same notebook with the order policy rate, BCPI growth,
USD/CAD, GDP growth, unemployment, CPI total (and its CPI-trim twin). Everything else identical, no backtest. Writes
to `reports/final_model_q3_policyfirst/`. The Bank cannot react to anything within the quarter; every variable can
react to a policy shock on impact.

## Shown to matter

- **The ordering of the policy rate.** It barely moves the unconditional forecast (CPI total 2.58% against 2.63% in
  2027Q4), but with the policy rate first a 25 bp hike raises CPI total on impact (+0.15 pp in 2026Q4) and GDP
  growth by 2.2 pp, wrong signs that most likely come from the Bank's same-quarter cuts in 2008-09 and 2020Q2 being
  read as policy surprises. The policy paths from the final ordering are the ones to present.
- The other specification choices are the final model's and are backed by its supporting notebooks.
