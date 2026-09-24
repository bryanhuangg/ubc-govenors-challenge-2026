"""Bridge to the R package ``bsvars`` (Bayesian structural VARs).

The team's SBVAR is estimated by ``bsvars`` (https://github.com/bsvars/bsvars):
a Gibbs sampler for a structural VAR with a lower-triangular structural
matrix, so shocks are identified in the *column order* of the data, and a
three-level hierarchical Minnesota-type prior whose overall shrinkage is
estimated. Its ``stationary`` flag per variable sets the own-lag prior mean
to zero instead of the random walk; use it for inflation rates, gaps and the
unemployment rate.

This module runs ``bsvars_fit.R`` (next to this file) in a subprocess and
reads the CSVs it writes back. Two entry points:

- :func:`fit` returns the full result (forecast quantiles for every
  variable, optional impulse responses) for a notebook.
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

Needs R with ``bsvars`` installed (``install.packages("bsvars")``). Rscript
is found from the ``RSCRIPT`` environment variable, the PATH, or the usual
Windows install folder. A fit on a 40-quarter, six-variable window with
1000 draws takes one to two seconds plus R start-up.
"""

from __future__ import annotations

import glob
import os
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

import numpy as np
import pandas as pd

R_SCRIPT = Path(__file__).with_name("bsvars_fit.R")


def rscript_path() -> str:
    """Locate Rscript: $RSCRIPT, then PATH, then C:/Program Files/R/R-*/bin."""
    env = os.environ.get("RSCRIPT")
    if env and Path(env).exists():
        return env
    on_path = shutil.which("Rscript")
    if on_path:
        return on_path
    candidates = sorted(glob.glob(r"C:/Program Files/R/R-*/bin/Rscript.exe"))
    if candidates:
        return candidates[-1]
    raise FileNotFoundError("Rscript not found; install R and bsvars, or set RSCRIPT to the Rscript executable")


@dataclass
class BsvarsResult:
    names: list[str]
    forecast: pd.DataFrame  # long: variable, horizon, mean, median, q05, q16, q84, q95 (data units)
    irf: pd.DataFrame | None  # long: variable, shock, horizon, median, q16, q84 (data units)

    def forecast_path(self, variable: str, stat: str = "median") -> np.ndarray:
        f = self.forecast[self.forecast.variable == variable].sort_values("horizon")
        return f[stat].to_numpy(dtype=float)

    def forecast_frame(self, index: pd.DatetimeIndex, stat: str = "median") -> pd.DataFrame:
        """Forecast of every variable as a wide frame, dated by quarter after ``index``."""
        wide = self.forecast.pivot(index="horizon", columns="variable", values=stat)[self.names]
        wide.index = pd.date_range(index[-1], periods=len(wide) + 1, freq="QS")[1:]
        return wide

    def irf_to(self, shock: str) -> pd.DataFrame:
        """Responses of every variable to one shock: rows = horizon, columns = MultiIndex (stat, variable)."""
        if self.irf is None:
            raise ValueError("fit was run with irf_horizon=0")
        sub = self.irf[self.irf.shock == shock]
        return sub.pivot(index="horizon", columns="variable", values=["median", "q16", "q84"])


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
) -> BsvarsResult:
    """Estimate with bsvars on ``data`` (columns in structural order) and
    return forecasts and, if ``irf_horizon > 0``, impulse responses, in data
    units. ``stationary`` names the columns whose own-lag prior mean should
    be zero. See the module docstring for ``standardize`` and ``shrink``.
    """
    if data.isna().any().any():
        raise ValueError("data contains NaN; bsvars needs a gap-free window")
    unknown = set(stationary) - set(data.columns)
    if unknown:
        raise ValueError(f"stationary names not in data: {sorted(unknown)}")
    flags = ",".join("1" if c in stationary else "0" for c in data.columns)

    with tempfile.TemporaryDirectory(prefix="bsvars_") as tmp:
        panel_csv = Path(tmp) / "panel.csv"
        data.to_csv(panel_csv, index=False)
        cmd = [rscript_path(), str(R_SCRIPT), str(panel_csv), tmp, str(lags), str(draws), str(burn),
               str(horizon), str(irf_horizon), str(seed), flags, "1" if standardize else "0", f"{shrink:g}", f"{hyper_s_AA:g}"]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(f"bsvars_fit.R failed (exit {proc.returncode}):\n{proc.stderr[-2000:]}")
        forecast = pd.read_csv(Path(tmp) / "forecast.csv")
        irf_path = Path(tmp) / "irf.csv"
        irf = pd.read_csv(irf_path) if irf_path.exists() else None
    return BsvarsResult(list(data.columns), forecast, irf)


class FittedBsvars:
    """What :func:`make_fit` returns: ``.forecast(h)`` gives the target's
    posterior path (median by default), as the backtester's FittedModel
    protocol wants."""

    def __init__(self, result: BsvarsResult, target: str, stat: str = "median"):
        self.result = result
        self.target = target
        self.stat = stat

    def forecast(self, horizon: int) -> np.ndarray:
        path = self.result.forecast_path(self.target, self.stat)
        if len(path) < horizon:
            raise ValueError(f"fit was run for {len(path)} steps, {horizon} requested")
        return path[:horizon]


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

    def _fit(train: pd.DataFrame) -> FittedBsvars:
        target = train.columns[0]
        res = fit(train[ordering], lags, stationary=stationary, horizon=horizon, draws=draws, burn=burn,
                  seed=seed, standardize=standardize, shrink=shrink, hyper_s_AA=hyper_s_AA)
        return FittedBsvars(res, target, stat)

    return _fit
