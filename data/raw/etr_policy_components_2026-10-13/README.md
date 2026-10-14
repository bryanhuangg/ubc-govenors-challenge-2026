# Frozen 2026 tariff-component calibration inputs

These inputs extend scenario calibration only. They do not replace historical
ETR, the macro panel or the team's six-variable main forecast.

The two Census files are Canada imports-for-consumption entries grouped by
HTS10, special-program code and rate provision. Quarter 2 is June year-to-date
minus March year-to-date. Both country totals and every HS2 chapter reconcile
exactly with the previously frozen source totals: imports USD 108,254,875,063
and calculated duties USD 3,282,891,773. ZIP CRC and field-layout checks are in
`extraction_manifest.json`. The correct zero-based RATE_PROV slice is 20:22;
22:26 is YEAR. An earlier failed parsing attempt was discarded before any
calibration or model run and remains in the external audit archive.

USMCA codes S/S+ and free rate provisions 10/18/19 were verified after extraction
against the Census definitions linked in `source_metadata.json`; eligible
entries must also have zero calculated duties. The raw extraction manifest's
"not yet verified" flag records its earlier extraction-time status.

`legal_scope_codes.json` freezes reviewed code prefixes from USITC 2026
Revision 21, U.S. note 51 (Section 338), notes 16/33/37/38/39/40/43 (potential
Section 232 coverage), civil-aircraft exceptions and September import bans.
Section 338 family 2's Section 232 exclusion is applied separately; family 3
can stack under the September amendment. Quartz note 41 is not Section 232;
announced December polysilicon note 42 is outside the October policy freeze.
The original PDF URL, hash and legal-annex source ledger are preserved.

Material, end-use, patent and some entry-specific exemptions cannot be resolved
from these public aggregates. The lower screening endpoint excludes potential
conditional coverage; the upper endpoint is deliberately broad, excludes
known civil-aircraft claims and unconditional listed metal coverage, and does
not assert that all ambiguous entries would be taxable. These are **outer
screening endpoints conditional on the frozen basket**, not exact realized ETR,
probability bounds or a legal opinion. In particular, broad upper eligibility
can contain other Section 232 exclusions that cannot be definitively classified
with these fields. No midpoint is selected.

The user-approved cases are a new 10% tariff on currently USMCA-free entries
outside retained Section 232/338 measures, and removal of current Section 338
additional 50% duties. Import bans stay fixed; their volume and substitution
effects are unquantified. October 13 coverage is held constant over the stress
test, rather than predicting all announced or future policy changes.

Fixed weights are the existing 2024 six-sector US-import weights, reused from
`../etr_tariff_risk_2026-10-13/`. They hold sector weights fixed; within-sector
product weights are frozen at 2026Q2. They are not fixed HTS10 weights or
Canada's total exports to all destinations. Both calculations are in ETR
percentage points, not percentage changes in ETR.

`sha256.json` verifies the ten input/evidence files. The public
`policy_components.py --check` also recomputes the entire calibration table.
