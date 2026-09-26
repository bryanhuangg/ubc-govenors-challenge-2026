"""Constants and thresholds shared across the screener.

Every judgement call the screener makes is a comparison against one of the
numbers below. Keeping them here means the verdict can be tuned in one place
and whoever presents the results can see exactly where the lines are drawn.
"""

from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]

#: Dates the Bank's own commentary keeps returning to, so judges will too.
BREAK_DATES = {
    "2008-09 financial crisis": "2008-09-01",
    "COVID-19 shock": "2020-03-01",
    "2022 tightening cycle": "2022-03-01",
}

#: Sub-samples used for descriptive stats. COVID otherwise poisons every moment.
SUBSAMPLES = {
    "pre-2020": (None, "2019-12-31"),
    "2020-2021": ("2020-01-01", "2021-12-31"),
    "post-2022": ("2022-01-01", None),
}

# --- Sample-size floors ------------------------------------------------------
#: Fewest observations a candidate needs before analysis is attempted.
MIN_OBS = 24
#: Fewest observations a transform must keep to be considered defined.
MIN_TRANSFORM_OBS = 12

# --- Seasonality (STL seasonal strength, 0..1) --------------------------------
STRONG_SEASONAL = 0.64
MODERATE_SEASONAL = 0.30

# --- Outliers ----------------------------------------------------------------
#: Robust z-score above which an observation is flagged.
OUTLIER_Z = 4.0
#: Share of flagged observations that earns a red flag in the verdict.
OUTLIER_SHARE_FLAG = 0.02

# --- Relationship to targets -------------------------------------------------
#: Peak |correlation| a leading variable needs to count as informative.
LEAD_CORR = 0.30
#: A pass whose only out-of-sample evidence is an RMSE ratio at or above this
#: (a gain under 2%), with no lead, is reported as marginal. Reporting only:
#: it never changes the recommendation.
MARGINAL_RMSE_RATIO = 0.98

# --- Economic reading ----------------------------------------------------------
#: HAC p-value below which the predictive-regression sign counts as evidence.
SIGN_PVALUE = 0.05
#: Shock half-lives, in years, that split "fast" and "slow" moving series.
FAST_HALF_LIFE_YEARS = 0.25
SLOW_HALF_LIFE_YEARS = 1.0

# --- Redundancy against the shortlist ----------------------------------------
NEAR_DUPLICATE_CORR = 0.90
OVERLAP_CORR = 0.70
VIF_CONCERN = 5.0

# --- Coverage red flags ------------------------------------------------------
THIN_HISTORY_YEARS = 10
STALE_PERIODS = 3
PUBLICATION_LAG_DAYS = 60
