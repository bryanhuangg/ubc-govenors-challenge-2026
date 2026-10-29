# Assumptions behind the trigger notebook (2026-10-12)

`2026-10-12_sbvar_triggers.ipynb`: how likely four macro triggers are, from history and from the SBVAR, and what
happens when they collide. Writes to `reports/triggers/`.

| Notebook | Role | Sample | Model |
|---|---|---|---|
| `2026-10-12_sbvar_triggers.ipynb` | likelihood and collision effects | 1996Q2-2026Q2, 121 quarters | final SBVAR plus `INFEXP_BOND`, eight lags, 5000 draws after 1000, seed 1 |

## Code

- `bsvars(..., save_draws=True)` keeps every simulated forecast path (`RFitResult.draws`, `.draw_paths(var)`).
  Off by default; nothing else changes.
- `src/helpers/triggers.py`: trigger flags on history and on draws, co-occurrence, a log AR(1) for Brent.
- `scenarios.impose` and `tariffs.*` come from the tariff workstream (branch merged in).

## Choices

- **Trigger sizes (matters).** "1 s.d." is the standard deviation of the series' own 4-quarter change over the
  sample. For GDP growth that is 3.5 pp (of the 4-quarter average), inflated by 2009 and 2020, and it needs
  shocks of about 2.1 s.d. in the model, beyond "modest".
- **"Within a year"** is any of the next four quarters. History flags overlap, so the effective sample is about
  a quarter of the quarter count.
- **Inflation risk premium proxy.** The bond-implied expectation (`INFEXP_BOND`), which contains the premium and
  expected inflation. It is ordered after CPI total and before the policy rate, with a stationary prior.
  Adding it moves the baseline (CPI 2.19% against 2.40% in 2027Q4 versus the final model).
- **Oil.** Brent at or above \$120 (quarterly average) for eight quarters, from 2026Q4, then back to \$91.08.
  Exogenous growth in the SBVAR, as in the oil-shock test. Its probability comes from an AR(1) in log Brent,
  not the SBVAR, and joint probabilities with oil assume independence.
- **Tariffs.** The Bank's effective tariff rate reaching 10% from 5.0% is 5/8 of the Bank's July 2025
  escalation (a broad 10% statutory tariff, +8 pp on its measure). Imposed on GDP growth and CPI (approach 1b of
  the tariff notebook). No model probability and no base rate: one episode in the data.
- **GDP and expectations** are pinned as outcomes through their own structural shocks, on top of whatever the
  other triggers do. Growth: +1 s.d. in each of four quarters, then released. Expectations: +1 s.d. over four
  quarters, held.
- **Collisions** add Brent's path and the tariff shocks first, then pin growth and expectations together. The
  interaction is the combination minus the sum of singles.

## Findings

- Oil at \$120 for two years has no historical frequency (one quarter at that level, 2008Q2). The Brent model
  gives a few percent.
- History puts expectations at 15%, growth at 8%, tariffs at under 2%; the SBVAR puts growth at 8% starting now
  and 17% in any year, expectations at 5% and 8%.
- Growth with expectations is the one combination that has happened (5.2% of quarters, lift 4.3); the model sees
  much less clustering.
- All four together: CPI +1.4 pp in 2027, policy rate +2.6 pp by 2028Q4. Oil with tariffs: GDP -1.7% at the trough
  and a policy rate that ends lower.
- The model is linear: interactions are zero except where outcomes are pinned together (small).
- The expectations proxy does not pass through to CPI, and oil lowers unemployment: both should be carried as
  caveats.

## Not done

- No probability for tariffs; `P_TARIFF` is there to set one.
- No nonlinear amplification between triggers.
- Probabilities and effects use revised data.
