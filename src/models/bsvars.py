"""Bridge to the R package ``bsvars`` (Bayesian structural VARs).

The team's SBVAR is estimated by ``bsvars`` (https://github.com/bsvars/bsvars):
a Gibbs sampler for a structural VAR with a lower-triangular structural
matrix, so shocks are identified in the *column order* of the data, and a
three-level hierarchical Minnesota-type prior whose overall shrinkage is
estimated. Its ``stationary`` flag per variable sets the own-lag prior mean
to zero instead of the random walk; use it for inflation rates, gaps and the
unemployment rate.

``bsvars_fit.R`` (next to this file) does the work; see ``_r.py`` for the
plumbing shared with the other R-backed estimators. Two entry points:

- :func:`fit` returns forecast quantiles for every variable and, if asked,
  impulse responses, in data units.
- :func:`make_fit` returns the ``fit(train_df)`` callable the backtester
  wants; its ``.forecast(h)`` is the posterior *median* path of
  ``train_df``'s first column, the target. The median, because a handful of
  explosive draws on a short window can wreck the mean.

Two knobs matter on short windows. ``standardize`` (default on) centres and
scales each series inside the window before estimation and maps results
back, because bsvars' prior precision is the same for every coefficient
whatever the regressor's scale. ``shrink`` multiplies the prior precision
on the autoregressive coefficients (1 = bsvars default), and ``hyper_s_AA``
is the scale of the hyperprior on the estimated overall shrinkage (bsvars
default 10; smaller = tighter).

Needs R with ``bsvars`` installed (``install.packages("bsvars")``). A fit on
a 40-quarter, six-variable window with 1000 draws takes one to two seconds
plus R start-up.
"""

from __future__ import annotations

from pathlib import Path
from typing import Sequence

import pandas as pd

from ._r import FittedR, RFitResult, flags, rscript_path, run_r_fit  # noqa: F401  (rscript_path re-exported)

R_SCRIPT = Path(__file__).with_name("bsvars_fit.R")

BsvarsResult = RFitResult  # kept for callers that imported the old name


def fit(
    data: pd.DataFrame,
    lags: int,
    *,
    stationary: Sequence[str] = (),
    horizon: int = 8,
    irf_horizon: int = 0,
    draws: int = 2000,
    burn: int = 500,
    seed: int = 1,
    standardize: bool = True,
    shrink: float = 1.0,
    hyper_s_AA: float = 10.0,
) -> RFitResult:
    """Estimate with bsvars on ``data`` (columns in structural order) and
    return forecasts and, if ``irf_horizon > 0``, impulse responses, in data
    units. ``stationary`` names the columns whose own-lag prior mean should
    be zero. See the module docstring for ``standardize`` and ``shrink``.
    """
    args = [lags, draws, burn, horizon, irf_horizon, seed, flags(data, stationary),
            1 if standardize else 0, f"{shrink:g}", f"{hyper_s_AA:g}"]
    return run_r_fit(R_SCRIPT, data, args)


def make_fit(
    lags: int,
    *,
    ordering: Sequence[str],
    stationary: Sequence[str] = (),
    horizon: int = 8,
    draws: int = 1000,
    burn: int = 500,
    seed: int = 1,
    standardize: bool = True,
    shrink: float = 1.0,
    hyper_s_AA: float = 10.0,
    stat: str = "median",
):
    """Build the backtester's ``fit(train_df)`` callable. ``train_df``'s first
    column is the target; columns are re-ordered to ``ordering`` before
    estimation so identification is by the structural order, not by which
    variable is being scored. ``horizon`` must cover the backtest's
    ``embargo + max(horizons)``."""
    ordering = list(ordering)

    def _fit(train: pd.DataFrame) -> FittedR:
        res = fit(train[ordering], lags, stationary=stationary, horizon=horizon, draws=draws, burn=burn,
                  seed=seed, standardize=standardize, shrink=shrink, hyper_s_AA=hyper_s_AA)
        return FittedR(res, train.columns[0], stat)

    return _fit
