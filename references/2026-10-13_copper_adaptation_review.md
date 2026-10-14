# Copper clause expansion — review as of October 13, 2026

**Updated status: the human subsequently confirmed 7A/8A.** Copper scope and concession policy are approved; numerical ETR calibration and new model results remain unresolved. The options below preserve the review history. Previously confirmed choices 1A/2A/3C/4A/5A with additional 5B/C/6A remain intact. See [confirmed design](2026-10-13_confirmed_tariff_design.md) and the [executed calibration-readiness notebook](../notebooks/2026-10-13_adapted_tariff_calibration_preflight.ipynb). New review and calibration analysis is by Irissie/Codex; the team estimator and all frozen history/results are unchanged.

## Official clause versus current actual policy

The historical escalation case described a 50% tariff on all copper imports. It supplied no HTS-level future crosswalk or 2026 exception treatment. That broad description is not equivalent to adding another 50pp to today's copper duties. [BoC July 2025](https://www.bankofcanada.ca/publications/mpr/mpr-2025-07-30/section-8/).

The April proclamation moved covered metals to full-customs-value assessment and set different rates by list. The June amendment and operative HTS refine eligibility and special treatment. Copper list 16(c)(v), within Chapter 74, generally enters under the 50% component. Four listed wire codes in 16(c)(viii) generally enter under a 25% component, with conditional alternatives. [April proclamation](https://www.whitehouse.gov/presidential-actions/2026/04/strengthening-actions-taken-to-adjust-imports-of-aluminum-steel-and-copper-into-the-united-states/); [June amendment](https://www.whitehouse.gov/presidential-actions/2026/06/further-adjusting-the-tariff-regimes-for-imports-of-aluminum-steel-and-copper-into-the-united-states/); [current HTS Chapter 99](https://hts.usitc.gov/reststop/file?release=currentRelease&filename=Chapter%2099).

For the listed wire, US-smelt/cast content meeting the threshold can receive a 10% metal component; qualifying manufacturing use can have other treatment, including zero or combined-rate ceilings. These conditions are not observable from the frozen import-value/duty columns. Do not apply a blanket 25% to every wire reporting cell. [CBP June implementation guidance](https://content.govdelivery.com/accounts/USDHSCBP/bulletins/41aa83d).

The current named copper lists do not cover every Chapter 74 heading or copper ores/concentrates. Non-membership means no coverage under **these named copper provisions**, not necessarily no other tax. Current normal duties, general measures and other sectoral measures must still be reconciled.

The older 2025 proclamation's possible 2027/2028 refined-copper rates required a later presidential determination; they were not an automatic schedule. No such automatic future tax is inserted here. [2025 proclamation](https://www.whitehouse.gov/presidential-actions/2025/07/adjusting-imports-of-copper-into-the-united-states/).

## Concrete decisions still needed

**7 — Copper scope.**

- **A (proposed): expanded copper commodity scope as primary, current named scope as sensitivity.** The expanded candidate is HS74 copper/articles, HS2603 copper ores/concentrates, HS262030 copper-rich residues, and genuinely qualifying copper in the four currently named wire codes. It excludes generic machines/electronics merely containing some copper. This is an explicit research crosswalk, not an official BoC legal list. The current-scope sensitivity uses only 16(c)(v)/(viii), subject to verified conditions.
- **B: current named scope only.** Simpler and narrower, but does not capture the old case's possible expansion to previously uncovered copper materials.
- **C: leave all copper treatment unchanged.** An explicitly partial ETR escalation; the historical copper clause is omitted from the quantified scope.

**8 — Existing copper-specific concessions inside the chosen basket.**

- **A: set the copper-specific component to 50% and withdraw lower copper-specific rates/purpose concessions for confirmed covered normal entries.** Existing 50% is retained, not doubled. This includes an explicit hypothetical removal of relevant lower-rate treatment, not a claim about actual law. Existing bans remain; ordinary base tariffs and customs regimes outside this copper-rate counterfactual remain separately accounted for.
- **B: retain verified conditional concessions, and set the remaining applicable copper component to 50%.** Some confirmed qualifying entries remain lower/zero; this is a qualified 50% adaptation, not literally a tax on every copper entry.

Neither selection authorizes filling unobserved material/use/approval fields with convenient values. Remaining data bridges must be separately disclosed. Expanded headings do not by themselves prove assessable full-value bases; Chapter 26 statistical content allocations and current duty treatment require review.

## How it enters the already confirmed experiment

| Reference copper component | Scenario copper component if 8A applies | Copper-component change only |
| ---: | ---: | ---: |
| 50% | 50% | 0pp |
| 25% | 50% | +25pp |
| 10% | 50% | +40pp |
| 0% | 50% | +50pp |

These are illustrative rate-component differences for the same confirmed assessable base, not calibrated aggregate ETR changes. A statutory copper rate of 50% does not mean national ETR equals 50%.

The human-selected two overlap variants remain: broader non-stacking versus only the historical four named sectors excluded. They also need an explicit rule for a newly created copper component. The proposed consistent implementation treats the scenario copper duty as a sector component in both variants: no new general 10% on it in the broader variant; the general component can rise from zero to 10% in the narrower variant. Under choice 2A, an already-applicable general 10% is not doubled. Recompute total component duties once per entry, retain other approved components and legal exemptions as specified, and report copper and broad-10% contributions separately. This prospective overlap interpretation is disclosed for review, not silently treated as settled law.

Copper is not among the sector components named for halving in the historical de-escalation assumptions; the proposed easing cases leave the copper component unchanged. The approved 338 sensitivities can separately affect a copper entry if genuinely covered. Nothing here infers that the copper channel's macro effect is zero.

Implementation remains 2026Q4. The external p8 input persists to the existing horizon end; the p2 innovation uses only the initial calibrated delta before endogenous evolution. Both ETR measurements, all four-chain gates, the unchanged six-variable p8 main forecast and existing matched controls remain as previously specified.

## Frozen reporting-cell audit

The disjoint groups below count codes and trade values, **not verified taxable entries or assumed copper-tax revenue**. Recorded duties combine applicable taxes. No rate or zero is inferred from that total, and no model shock is computed from these screens.

| Group | Positive-value cells | Q2 imports, USD | Aggregate basket % | Fixed-group basket % |
| --- | ---: | ---: | ---: | ---: |
| current_note16_c_v | 120 | 134,071,284 | 0.1238 | 0.1221 |
| current_note16_c_viii_conditional_wire | 37 | 33,173,218 | 0.0306 | 0.0302 |
| HS74_outside_current_note16_c_v | 36 | 733,983,585 | 0.6780 | 0.6684 |
| candidate_2603_ores_concentrates | 0 | 0 | 0.0000 | 0.0000 |
| candidate_262030_copper_residues | 2 | 1,282,781 | 0.0012 | 0.0012 |

Frozen Census entries still reconcile to Q2 imports of 108,254,875,063 USD and calculated duties of 3,282,891,773 USD. Fixed weights are the same 2024 six-group weights; all these copper candidates sit in Other chapters, so aggregate versus fixed-weight contributions differ. No incomplete Q3 or refreshed estimation data is used.

Current Chapters 26 and 74 were downloaded as supplementary classification evidence only, both 2026 Revision 21; the frozen Chapter 99 copy is hash-verified. Source URLs and hashes are in the accompanying copper source registry. The old sources, notebooks and custom experiments are retained. Choices 7/8 are subsequently confirmed; numeric ETR calibration remains unresolved, and no new R estimation occurs in this review.
