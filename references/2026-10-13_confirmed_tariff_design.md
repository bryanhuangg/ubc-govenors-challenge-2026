# Confirmed adapted-scenario design — October 13, 2026

The subsequent user-directed presentation method is now implemented in the
[October 14 executed BoC-inspired bridge notebook](../notebooks/2026-10-14_BoC_inspired_tariff_risk.ipynb).
Its empirical component and coverage approximations are explicit new
assumptions. The preflight status below is historical; exact entry-level
translation remains unresolved and is not claimed by the new component study.

The human confirmed choices 1A, 2A, 3C, 4A, 5A as primary with 5B/5C additional checks, 6A, and subsequently **7A/8A**. All eight policy choices are now recorded; complete numeric calibration and new runs are not yet complete. The historical review is retained separately in [the conversion table](2026-10-13_tariff_scenario_translation.md). The [executed English calibration-readiness notebook](../notebooks/2026-10-13_adapted_tariff_calibration_preflight.ipynb) distinguishes confirmed policy from unresolved numeric inputs.

The subsequent direct human reply also authorizes verified **joint interval
calibration**, with no midpoint or probability assumption. No permission is
outstanding. The [joint calibration requirements](2026-10-14_interval_calibration_requirements.md)
record the remaining input gates; the earlier executed preflight remains a
historical audit, not completed adapted-scenario results.

| Case | Confirmed future change | Interpretation |
| --- | --- | --- |
| E: extended non-stacking | Remove the specified general CUSMA exemption; keep already-general-10% entries at 10%; no added general levy on named historical sectors or other 232/338 goods | One of two equal-priority overlap checks; current-sector exclusion is an added assumption |
| E: historical named non-stacking | Same general rule; exclude named steel/aluminum/autos/parts, apply the broad component on other 232/338 treatment where not already general-10% | Other equal-priority overlap check; hypothetical future stacking requires explicit disclosure |
| D: primary | Halve current applicable steel/aluminum and auto/parts sector duty components; retain valid tax bases and exemptions; retain 338 | Narrow official-direction adaptation, not a new official BoC scenario |
| D: 338 half | Primary sector easing plus cut 338 additional rate 50% to 25% | Additional custom easing sensitivity |
| D: 338 withdrawal | Primary sector easing plus remove 338 additional 50% | Additional custom easing sensitivity |

All start in 2026Q4. Current bans remain; no finite tariff substitute is assigned. Normal base tariffs remain. The original external ten-quarter horizon starts 2026Q3, so its first quarter is common and nine quarters change. Both Census aggregate and fixed-2024 six-group ETR are calibrated separately. External p8 persistence and p2 initial innovations are separate experiments; four-chain settings and all diagnostic thresholds remain unchanged. Existing results and source code remain untouched.

## Relation to official assumptions

Broad 10% coverage and sector easing preserve the direction of the [July 2025 official cases](https://www.bankofcanada.ca/publications/mpr/mpr-2025-07-30/section-8/). Current coverage, general-10% replacement rather than doubling, treatment of new sectors/338, and the Q4 start are explicit adaptations. No claim is made that this is the uniquely closest official interpretation. The 338 half/withdrawal checks are additional custom assumptions. The [July 2026 baseline](https://www.bankofcanada.ca/publications/mpr/mpr-2026-07-15/tariff-assumptions/) has a July 10 cutoff; its 5.0% policy average is not Census ETR.

The original six questions omitted the copper clause; subsequent human choices 7A/8A resolve its policy direction. Expanded identifiable copper commodities are primary, the current named copper list is the scope sensitivity, and lower copper-specific rate/use concessions are withdrawn on verified covered normal entries to raise the copper component to 50%. Already-50% copper is not taxed by another 50pp. This gives four escalation variants (two copper scopes × two overlap treatments) and three easing variants. The crosswalk and complete choices are frozen in [the adaptation input folder](../data/raw/etr_adaptation_2026-10-13/README.md). Verified assessable values and other legal qualification remain necessary. Canadian retaliation and wider official macro channels remain outside this ETR-only experiment.

## Frozen-data sufficiency check

The frozen Census extract has HS10, program code, rate-provision code, import values and total calculated duties. It does not have metal-weight fractions, approved vehicle US-content values, purpose-specific exemptions or disaggregated duty components. Consequently halving a sector component cannot be replaced by halving all recorded duties, and positive duties cannot be used to declare that the general CUSMA exemption is absent.

The following audit reports **potential reporting cells**, which can overlap. Values are not taxable bases, legal bounds, calibrated shocks or probabilities. No missing field is imputed.

| Issue | Positive-value cells | Q2 imports, USD | Aggregate basket % | Fixed-group basket % |
| --- | ---: | ---: | ---: | ---: |
| metal_material_threshold | 1975 | 5,136,844,594 | 4.7451 | 5.0456 |
| vehicle_non_US_content_and_approval | 71 | 7,527,902,584 | 6.9539 | 8.0250 |
| parts_use_eligibility_offsets | 978 | 5,401,028,571 | 4.9892 | 5.3092 |
| civil_exception_within_338 | 356 | 1,001,101,819 | 0.9248 | 0.9116 |
| CUSMA_claim_with_positive_recorded_duties | 2330 | 11,804,483,103 | 10.9043 | 12.8376 |

Remaining prerequisites: verify product qualifications; obtain or explicitly define bridges for the unobserved sector-duty bases and collection; reconcile joint policy-reference and announced-future rules. The previously saved custom endpoint arithmetic is not a substitute for these checks. No point ETR input or new model result is produced until these prerequisites are satisfied. A shared numeric reference cancels in the linear paired forecast difference, but the policy-to-duty delta still needs identification. The executed notebook demonstrates conditional copper arithmetic and a vehicle-only component envelope without adopting either as a complete shock. Proposed calibration-uncertainty ranges are separate from posterior uncertainty; no midpoint or probability distribution is chosen.

The public [Census API variable list](https://api.census.gov/data/timeseries/intltrade/imports/hs/variables.html) also offers dutiable value, and the [statistical-program definition](https://www.census.gov/foreign-trade/guide/sec2.html) describes calculated duties and dutiable value. These are potential supplementary fields. Our inference is that their availability alone does not identify every approved non-US-content share, use condition or separate duty component; no unavailable entry-level field is filled from total duties or total dutiable value in this audit. Historical series have not been refreshed.

After specified inputs are checked and run, use: **Scenarios adapted from official BoC assumptions to the updated policy environment, with explicitly stated ETR calibration assumptions.**

Estimator provenance remains: **Original team SBVAR estimator, with an additional posterior-export and scenario-analysis layer.**
