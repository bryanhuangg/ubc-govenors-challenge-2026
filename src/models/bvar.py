"""Bridge to the R package ``BVAR``: a reduced-form Bayesian VAR.

Minnesota prior with the overall tightness estimated by Metropolis-Hastings
(Kuschnig and Vashold, 2021; hierarchical in the Giannone-Lenza-Primiceri
sense). No structural identification, so no impulse responses: this is the
forecasting counterpart to ``bsvars``. ``stationary`` names the columns whose
own-lag prior mean should be zero rather than a random walk. Point forecasts
are the posterior median.

Needs R with ``BVAR`` installed (``install.packages("BVAR")``). A fit on a
40-quarter, six-variable window with 2000 kept draws takes about two seconds
plus R start-up.
"""

from __future__ import annotations

from pathlib import Path
from typing import Sequence

import pandas as pd

from ._r import FittedR, RFitResult, flags, run_r_fit

R_SCRIPT = Path(__file__).with_name("bvar_fit.R")


def fit(
    data: pd.DataFrame,
    lags: int,
    *,
    stationary: Sequence[str] = (),
    horizon: int = 8,
    draws: int = 2000,
    burn: int = 1000,
    seed: int = 1,
) -> RFitResult:
    """Estimate with BVAR on ``data`` and return forecast quantiles in data units."""
    return run_r_fit(R_SCRIPT, data, [lags, draws, burn, horizon, seed, flags(data, stationary)])


def make_fit(
    lags: int,
    *,
    stationary: Sequence[str] = (),
    horizon: int = 8,
    draws: int = 2000,
    burn: int = 1000,
    seed: int = 1,
    stat: str = "median",
):
    """Build the backtester's ``fit(train_df)`` callable; ``.forecast(h)`` is
    the posterior median path of ``train_df``'s first column."""

    def _fit(train: pd.DataFrame) -> FittedR:
        res = fit(train, lags, stationary=stationary, horizon=horizon, draws=draws, burn=burn, seed=seed)
        return FittedR(res, train.columns[0], stat)

    return _fit
