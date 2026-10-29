# Assumptions behind the October 11 tariff scenarios

Covers `2026-10-11_sbvar_tariff_scenarios.ipynb`. Everything not listed here is as in
`2026-10-05_assumptions.md` (the final model: order 1, eight lags, CPI total, bsvars with its
hierarchical Minnesota prior, in-window standardisation, posterior medians, seed 1, latest vintages,
sample 1996Q2-2026Q2). The scenario design follows the tariff workstream (Irissie's
`Tariff Risk` deck and research companion, 8 October 2026) and Prof. Jaccard's advice recorded in the
team notes.

| Notebook | Role | Sample | Folds |
|---|---|---|---|
| `2026-10-11_sbvar_tariff_scenarios.ipynb` | De-escalation, current regime and escalation of US tariffs, three ways and on two ETR measures | 1996Q2-2026Q2 | none |

## Code

TPU is a registered panel series (`data.tpu()`, `panel.SERIES["TPU"]`). The ETR measures, the
scenario paths and the Bank's July 2025 deviation are in `src/helpers/tariffs.py`; the conditional-forecast method, deviations, red-flag checks and scenario
weights are in `src/helpers/scenarios.py`, which works on any bsvars result and imports no model. The
notebook only sets parameters, runs the four fits in parallel and draws the charts (about five minutes).

## Data added for this notebook

- **`data/raw/tpu_monthly.csv`**: the Caldara, Iacoviello, Molligo, Prestipino and Raffo trade policy
  uncertainty index, monthly from 1960, cached by `helpers.data.tpu()` from
  `matteoiacoviello.com/tpu_files/tpu_web_latest.xlsx` (downloaded 2026-10-11, through September
  2026). It is the series in the tariff deck, although the deck links to policyuncertainty.com, whose
  categorical trade index is a different series. The panel's `TPU` is the quarterly mean of the
  monthly index (a partial latest quarter is dropped), entered as 100 x ln. The deck uses the
  workbook's own quarterly series, so a quarter can differ slightly (2026Q1: 354.6 here, 354.5 in the
  deck; 2026Q2 is identical at 194.9).
- **`data/raw/etr_realised_quarterly.csv`**: realised ETR, US calculated duties on imports for
  consumption from Canada over those imports, 2015Q1-2026Q2, copied from the table in Irissie's
  research companion (Census IMDB monthly files; her calculation, not re-derived here).
- **`data/raw/boc_etr_vintages.csv`**: the Bank's US effective tariff rate on Canadian goods, one value
  per MPR (before 2025, July 2025 to July 2026), from Irissie's tariff exposure workbook.

## Choices

- **Two ETR measures, kept apart.** The Bank's measure (statutory rates on fixed 2024 export weights,
  5.0% now) and the realised series (duties collected, 3.03% in 2026Q2) are not the same object; every
  ETR-based scenario is run on both so the team can choose. **(matters for Plan 2; not for Plan 1b)**
- **Quarterly histories.** Realised ETR before 2015 is set to the 2015-17 import-weighted mean (0.071%):
  Canada-US tariffs were close to zero under the FTA/NAFTA, and Census calculated duties exclude the
  softwood-lumber anti-dumping and countervailing deposits. The Bank's measure is 0.1% before 2025,
  1.5% in 2025Q1 (the March 2025 tariffs were in force for about a month of the quarter, an assumption)
  and each MPR's value from the quarter before its publication.
- **Escalation is a broad 10% statutory tariff, mapped to an ETR, not ETR = 10%.** On the Bank's measure
  the ETR rises by 10 x `UNCOVERED`, the share of Canada-to-US goods exports not already tariffed, set
  to 0.80 (the deck: about 15% of exports in sector-tariff industries plus about 5% under the newest
  measures). On the realised measure the same rise is scaled by today's realised-to-statutory ratio
  (3.03 / 5.0 = 0.61). Escalation is therefore 13.0% on the Bank's measure and 7.9% realised. Both are
  parameters at the top of the notebook. If a broad tariff were collected in full (no CUSMA claims to
  make), the realised escalation would be higher, about 11%. **(matters for Plan 2)**
- **De-escalation** is the pre-trade-war level, 0.1% (Bank) or 0.07% (realised), per the deck and
  Prof. Jaccard. It is milder for TPU: back to its 2015-17 mean (55) over four quarters.
- **Timing and persistence.** Every scenario starts in 2026Q4; 2026Q3 is held at the current regime (TPU's
  2026Q3 value, 222, is observed). Escalation is run held to the end of 2028 ("24 months") and
  temporary (four quarters, then a linear unwind over four), because the duration of the wedge matters
  as much as its size. TPU escalation returns to the 2025Q2 peak, 782.
- **Read as scenario minus current regime**, never as levels attributed to tariffs (the deck's rule). The
  current regime holds the ETR or TPU at today's value; in Plan 1b it is the final model's forecast.
- **Imposing a path** uses the conditional-forecast method of `2026-10-11_sbvar_policy_paths.ipynb`:
  the sequence of the targeted variable's own structural shocks that puts it on the path, from median
  impulse responses, solved exactly in structural order.
- **Plan 1a (TPU) and Plan 2 (ETR)** add the tariff variable ordered first, as the oil notebook
  orders the energy index: it does not respond to Canadian variables within the quarter. Random-walk
  prior on it, like USD/CAD and the policy rate.
- **Plan 1b calibration.** The Bank's July 2025 MPR escalation scenario is the same policy package as
  the team's escalation (broad 10% on Canadian goods; Canada's counter-tariffs doubled to about
  C$120bn), so its deviation from the Bank's current-tariff scenario is used at full size for
  escalation on both measures, and scaled linearly by the ETR change for de-escalation (-0.61 of it on
  both measures, which is why the two measures give the same Plan 1b answer). The Bank's paths are as
  transcribed in the tariff deck (quarterly CPI to one decimal, GDP index), not read from the MPR's own
  data. GDP's deviation is turned into q/q annualised growth and imposed with GDP's own shock; in the
  "demand + cost" variant CPI's deviation is imposed with CPI's own shock as well. The CPI deviation
  includes Canada's counter-tariffs, so for a scenario without retaliation it overstates the price
  effect. No temporary escalation, since the Bank published only a persistent one.
- **Scenario weights** are a sensitivity exercise, not probabilities. Break-even = the escalation
  weight at which the weighted 2027-average policy-rate deviation reaches 25 bp in absolute value,
  with de-escalation at 0% or 20%. The model's rate path is a consistency check, not proof.
- **Not done here:** the tariff x oil joint stress test (the oil-shock notebook is on
  `notebooks/oil-shock-scenarios`), the CPI-trim model, and uncertainty bands on scenario deviations
  (only medians are imposed, as in the policy-path notebook).

## Findings

Scenario minus current regime, posterior medians; 2027 = average of its four quarters.

- **Plan 1b (calibrated level channel) is the only coherent answer.** 24-month escalation: GDP level
  -1.7% by 2027Q4, CPI +0.35 pp in 2027 (peak +0.5 in 2027Q4) with the cost channel and -0.43 pp
  without it, unemployment +1.1 pp in 2027 (+1.4 by 2028), policy rate -0.31 pp in 2027 and -0.75 pp
  by 2028Q4. De-escalation is about 0.6 of the mirror. All shocks about one s.d. or less. The model's
  unemployment response (about 0.85 pp per 1% of GDP, +0.44 pp in the first quarter) is steeper than
  usual, and the CAD appreciates through lags, which should not be read as a tariff effect.
  **(matters)**
- **The ETR measure does not change Plan 1b**: the paths agree to the second decimal, because both
  measures describe the same policy. It only matters where the response is estimated. **(matters for
  the choice the team was weighing)**
- **Plan 1a (TPU) has the wrong signs**: escalation raises GDP and lowers unemployment, de-escalation
  lowers GDP, and escalation needs a 5.4 s.d. shock. TPU spiked in 2018 and 2025 alongside strong or
  front-run activity, so the estimated shock is not an investment-delay shock. Adding TPU also lifts
  the unconditional 2027 CPI forecast from 2.7% to 3.4%. **(matters)**
- **Plan 2 (ETR in the SBVAR) is not credible**: shocks of 11-29 s.d.; escalation raises CPI by about
  1 pp in 2027 and up to 2 pp by 2028 while unemployment falls 1.25 pp and the CAD strengthens. The
  tariff quarters overlap the 2026 oil shock. The two measures give the same shapes and red flags; the
  Bank's has the larger impact, the realised the larger CPI effect by 2028. **(matters)**
- **Weights**: with 20% on de-escalation, Plan 1b never moves the 2027 policy rate by 25 bp; with
  none, an 80% escalation weight is needed for a cut.
- **Reading**: the tariff block supports hold, with the risk on the cut side under escalation.
