"""Shared plumbing for estimators that run in R.

Each R-backed model is one ``*_fit.R`` script next to its Python module. The
script takes a panel CSV and an output directory, estimates, and writes
``forecast.csv`` (long: variable, horizon, mean, median, q05, q16, q84, q95)
plus optionally ``irf.csv``, ``draws.csv`` and ``stability.csv``. :func:`run_r_fit` handles the temp directory,
the subprocess and reading the CSVs back, so each module only builds its
argument list.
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
    raise FileNotFoundError("Rscript not found; install R, or set RSCRIPT to the Rscript executable")


@dataclass
class RFitResult:
    """Forecast quantiles (and optional IRFs) in data units, as the R script wrote them."""

    names: list[str]
    forecast: pd.DataFrame  # long: variable, horizon, mean, median, q05, q16, q84, q95
    irf: pd.DataFrame | None = None  # long: variable, shock, horizon, median[, q16, q84]
    draws: pd.DataFrame | None = None  # draw, horizon, one column per endogenous variable (save_draws only)
    stability: pd.DataFrame | None = None  # draw, max_modulus of the companion matrix (bsvars only)

    def forecast_path(self, variable: str, stat: str = "median") -> np.ndarray:
        f = self.forecast[self.forecast.variable == variable].sort_values("horizon")
        return f[stat].to_numpy(dtype=float)

    def forecast_frame(self, index: pd.DatetimeIndex, stat: str = "median") -> pd.DataFrame:
        """Forecast of every variable as a wide frame, dated by quarter after ``index``."""
        wide = self.forecast.pivot(index="horizon", columns="variable", values=stat)[self.names]
        wide.index = pd.date_range(index[-1], periods=len(wide) + 1, freq="QS")[1:]
        return wide

    def draw_paths(self, variable: str) -> np.ndarray:
        """Every simulated forecast path of ``variable``: rows = posterior draws, columns = horizon."""
        if self.draws is None:
            raise ValueError("fit was run without save_draws=True")
        return self.draws.pivot(index="draw", columns="horizon", values=variable).to_numpy(dtype=float)

    def irf_to(self, shock: str) -> pd.DataFrame:
        """Responses of every variable to one shock: rows = horizon, columns = (stat, variable)."""
        if self.irf is None:
            raise ValueError("fit was run without impulse responses")
        sub = self.irf[self.irf.shock == shock]
        stats = [c for c in ("median", "q16", "q84") if c in sub.columns]
        return sub.pivot(index="horizon", columns="variable", values=stats)


class FittedR:
    """The backtester's FittedModel: ``.forecast(h)`` is one variable's path."""

    def __init__(self, result: RFitResult, target: str, stat: str = "median"):
        self.result = result
        self.target = target
        self.stat = stat

    def forecast(self, horizon: int) -> np.ndarray:
        path = self.result.forecast_path(self.target, self.stat)
        if len(path) < horizon:
            raise ValueError(f"fit was run for {len(path)} steps, {horizon} requested")
        return path[:horizon]


def run_r_fit(script: Path, data: pd.DataFrame, args: Sequence[object]) -> RFitResult:
    """Write ``data`` to a temp CSV, run ``script <panel.csv> <out_dir> *args``, read the CSVs back."""
    if data.isna().any().any():
        raise ValueError("data contains NaN; the estimator needs a gap-free window")
    with tempfile.TemporaryDirectory(prefix="rfit_") as tmp:
        panel_csv = Path(tmp) / "panel.csv"
        data.to_csv(panel_csv, index=False)
        cmd = [rscript_path(), str(script), str(panel_csv), tmp, *(str(a) for a in args)]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(f"{script.name} failed (exit {proc.returncode}):\n{proc.stderr[-2000:]}")
        forecast = pd.read_csv(Path(tmp) / "forecast.csv")
        irf_path = Path(tmp) / "irf.csv"
        irf = pd.read_csv(irf_path) if irf_path.exists() else None
        draws_path = Path(tmp) / "draws.csv"
        draws = pd.read_csv(draws_path) if draws_path.exists() else None
        stab_path = Path(tmp) / "stability.csv"
        stability = pd.read_csv(stab_path) if stab_path.exists() else None
    return RFitResult(list(data.columns), forecast, irf, draws, stability)


def flags(data: pd.DataFrame, names: Sequence[str]) -> str:
    """Comma-separated 0/1 per column marking membership in ``names``."""
    unknown = set(names) - set(data.columns)
    if unknown:
        raise ValueError(f"names not in data: {sorted(unknown)}")
    return ",".join("1" if c in names else "0" for c in data.columns)
