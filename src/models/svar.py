"""Bridge to the R package ``vars``: least-squares VAR, Cholesky-identified SVAR.

The frequentist baseline. ``vars::VAR`` fits by OLS equation by equation;
``vars::SVAR`` with a lower-triangular ``Amat`` gives the same recursive
identification bsvars uses, in column order. The forecast does not depend
on the identification at all, so as a forecasting model this is simply an
unshrunk VAR: with six variables and four lags on a 40-quarter window it has
25 coefficients per equation for 36 observations, which is the comparison
point for what the Bayesian priors buy.

Needs R with ``vars`` installed (``install.packages("vars")``). A fit is
instant; the cost is R start-up.
"""

from __future__ import annotations

from pathlib import Path
from typing import Sequence

import pandas as pd

from ._r import FittedR, RFitResult, run_r_fit

R_SCRIPT = Path(__file__).with_name("svar_fit.R")


def fit(data: pd.DataFrame, lags: int, *, horizon: int = 8, irf_horizon: int = 0) -> RFitResult:
    """OLS VAR on ``data`` (columns in structural order); forecast quantiles are
    the normal forecast-error bands. ``irf_horizon > 0`` adds point IRFs."""
    return run_r_fit(R_SCRIPT, data, [lags, horizon, irf_horizon])


def make_fit(lags: int, *, ordering: Sequence[str] | None = None, horizon: int = 8):
    """Build the backtester's ``fit(train_df)`` callable; ``.forecast(h)`` is
    the OLS point forecast of ``train_df``'s first column. ``ordering`` is
    accepted for symmetry with bsvars but does not affect forecasts."""
    ordering = list(ordering) if ordering is not None else None

    def _fit(train: pd.DataFrame) -> FittedR:
        cols = ordering or list(train.columns)
        res = fit(train[cols], lags, horizon=horizon)
        return FittedR(res, train.columns[0], "mean")

    return _fit
