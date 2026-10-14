# Joint interval calibration: authorization and remaining gates

**Subsequent presentation decision:** the human delegated a simpler method
built on BoC's approach. The new
[executed point-bridge notebook](../notebooks/2026-10-14_BoC_inspired_tariff_risk.ipynb)
and [assumptions](../notebooks/2026-10-14_BoC_tariff_bridge_assumptions.md)
record that separate, completed conditional experiment. It does not claim
these interval gates have been solved or relabel outer bounds as attainable.
The requirements below remain the record for exact joint-range work.

All eight policy choices are confirmed. The human also approved interval
calibration: use verified joint feasible ranges for missing information,
choose no midpoint or probability distribution, and distinguish calibration
ranges from posterior intervals. This authorization is sufficient to proceed;
there is no outstanding permission request.

The earlier [executed preflight](../notebooks/2026-10-13_adapted_tariff_calibration_preflight.ipynb)
is a historical readiness audit, not the completed interval calculation.
Its conditional copper subtotal and vehicle-only envelope are not complete
adapted-scenario input bounds. Neither the prior custom component experiment
nor its endpoints may substitute for the approved scenarios.

## Constraints that the numerical calibration must implement

| Gate | Evidence and missing information | Required treatment |
| --- | --- | --- |
| Vehicle and parts bases | Current Chapter 99 note 33(d) uses approved non-US vehicle content. Notes 33(f), (h), and (p) distinguish listed parts, qualifying treatment and importer-certified production/repair use. Frozen HS10/program/rate-provision totals lack the latter fields. | Bound unobserved qualifying/taxable fractions jointly. Do not treat the explicit parts code list as exhaustive or halve all calculated duties. |
| Sector stacking | Current Chapter 99 note 33(f) excludes specified metals duties on qualifying automobile parts. Note 51(c) excludes the family-2 Section 338 component on specified sector treatment; it does not exempt all three 338 families or every 232 heading. | Enumerate permissible combinations before maximizing or minimizing the total change. Do not sum independently maximal tax components. |
| General exemption | A generally exempt CUSMA entry can still incur sector or other duties. The frozen duty total does not identify its general component. | Do not reuse the earlier custom zero-total-duty mask as the adapted general-coverage rule. Retain the already-general-10% rule and distinguish unknown qualification from ineligibility. |
| Time and collection bridge | Frozen imports/duties describe 2026Q2, while adapted changes start 2026Q4. The source inventory also includes announced later measures. | Reconcile the reference and alternative under the same dated rules and explicit collection assumptions. Historical duties do not by themselves identify future component collection. |

These are input-calibration gates, not R convergence failures. Missing fields
do not prevent interval analysis in principle. However, independent marginal
limits or broad code-screening supersets do not certify the approved joint
feasible range. A conservative outer enclosure must be identified as such;
it must not be silently reported as attainable policy endpoints.

## Completion criteria

For every seven-case/two-measure input, retain the permitted states or other
joint support definition, source links, numeric lower/upper deltas, their
derivation and treatment of timing. Explicitly identify any endpoint that is
only an outer bound. Run only cases for which the approved type of range is
verified; leave unverified cases missing rather than zero.

Then propagate the approved range through the unchanged original team p8
external-path code and p2 innovation analysis. Report the policy-input range
separately from posterior uncertainty. Preserve all existing diagnostics,
draws, source code and original six-variable main forecast.

## Source and code provenance

The legal references above are the already-frozen USITC Chapter 99, Revision
21 (2026), SHA256
`07911877d541dce23ddef3f89aa05503faa5acb03fd95715f4ee1ba9ea2a53ad`.
Its archive and official URL are in the [source registry](../data/raw/etr_adaptation_2026-10-13/source_registry.json).
The policy selections and their distinction from official assumptions are in
the [confirmed design](2026-10-13_confirmed_tariff_design.md).
This requirements document is new Irissie/Codex work, not team estimation code.
