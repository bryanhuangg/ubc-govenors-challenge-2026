# BoC-inspired tariff scenario bridge

The human delegated the choice of a presentation-suitable methodology that
builds on BoC's approach. This changes the main calibration from attempted
entry-level interval identification to an explicit empirical component bridge.
The earlier interval audit remains separate; its outer endpoints are not
relabeled as attainable policy inputs. No statistical model setting changes.

BoC weights product tariff rates by 2024 export shares and accounts for
qualification assumptions under limited data. We retain this principle with
the supplied fixed 2024 six-group US mirror-import shares, holding the Q2
within-group composition fixed. This is a coarser approximation than BoC's
product-level weights. Q2 aggregate weights provide the measurement comparator.

For a named, mutually exclusive observable portfolio j, estimate an effective
taxable-share proxy:

    q_j = clip((observed_Q2_rate_j - normal_2024_proxy_j) / statutory_cap_j, 0, 1)

The normal-duty proxy is the Q2-import-weighted average of the frozen 2024
HS2 duty rates. Ordinary caps are 50% for steel/aluminum and 25% for listed
non-CUSMA auto parts and passenger vehicles. Halving the ordinary sector
component changes its effective rate by -0.5 * statutory_cap_j * q_j.
This is not halving all calculated duties. The proxy can be contaminated by
changing AD/CVD or other duties; it is not an identified 232 revenue amount
or an observed vehicle non-US-content share. Exceptional material-origin
rates and unlisted importer-certified parts are outside this ordinary,
observable-component benchmark.

Escalation removes the general exemption on the specified screened basket,
retains an already-general-10% component, and uses the approved copper scope.
Standard copper rates are the explicit benchmark: current 50% stays 50%,
named wire 25% rises to 50%, and added commodities receive 50%. Screened value
is treated as taxable; unobserved material/use concessions are not recovered.
Family-2 338 displaced by the new copper component is subtracted rather than
double-counted. The main exclusion is the extended non-stacking version;
alternate scope/overlap rules remain calibration sensitivities.

CUSMA S/S+ claims are an observable eligibility proxy even with positive
total duties. Missing unclaimed eligibility, conditional scope and customs
exceptions are not uniquely reconstructed; ordinary-entry/code screens are
declared approximations. The primary easing retains 338; half/withdrawal
are additional custom sensitivities, not official BoC easing assumptions.

Weighted policy-component differences are translated one-for-one into Census
ETR percentage-point changes. This bridge, full collection on newly covered
screened value and unchanged composition are research assumptions. The common
computational reference adds standard general/338 components to the Q2 anchor;
it is neither observed October ETR nor a complete current-policy forecast.
Only paired differences are interpreted. BoC's 5.0% policy average does not
replace either Census history or the computational reference.

Changes begin 2026Q4 and last nine quarters through 2028Q4 in the existing
ten-quarter external horizon. The six-variable, same-sample p8 external-path
experiment is the presentation method. Seven-variable p2 innovations, p1/p4,
ordering and prior sensitivity remain appendix comparisons; a one-time
innovation is not the same intervention as a persistent external path.
Selected component benchmarks are frozen over this horizon; future statutory
expiries and other announced measures are outside this component experiment.

Historical data remain frozen through 2026Q2. Team R estimation/forecast code,
four chains, recorded seeds/budgets/priors, convergence thresholds, all draws
and the original full-history six-variable p8 main forecast are unchanged.
The calibrated inputs are fixed before new scenario runs, without selection
by response sign. Posterior intervals condition on the bridge assumptions;
they do not include calibration uncertainty or event probabilities. No pure
tariff causal effect or independent validation of hold is claimed.

Source: [BoC tariff calculation method](https://www.bankofcanada.ca/publications/mpr/mpr-2025-10-29/section-8/),
[historical scenario directions](https://www.bankofcanada.ca/publications/mpr/mpr-2025-07-30/section-8/),
and [July 2026 baseline context](https://www.bankofcanada.ca/publications/mpr/mpr-2026-07-15/tariff-assumptions/).
All bridges, portfolios, qualification proxies and the coarse weight design
are new Irissie/Codex analysis; BoC does not supply these numerical inputs.
