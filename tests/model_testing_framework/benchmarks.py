"""Naive/simple benchmark models every candidate spec is compared against.

Each benchmark exposes the same `fit(train_df, target, **params) ->
FittedBenchmark` / `FittedBenchmark.forecast(horizon)` shape as a candidate
ModelSpec's `fit`/`FittedModel` (see spec.py), so backtesting.py and
monte_carlo.py can treat the two identically. Registered in
BENCHMARK_REGISTRY under the name the CSV log's `benchmark` column uses -
adding a new benchmark later means writing a `fit` function and decorating it
`@BENCHMARK_REGISTRY.register("name")`.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from statsmodels.tsa.ar_model import AutoReg

from .registry import Registry

BENCHMARK_REGISTRY: Registry = Registry("benchmark")

# data/raw/boc_mpr_forecasts.csv, relative to this file
# (tests/model_testing_framework/benchmarks.py -> repo root is 2 parents up).
DEFAULT_MPR_PATH = Path(__file__).resolve().parents[2] / "data" / "raw" / "boc_mpr_forecasts.csv"


class BenchmarkDataUnavailable(RuntimeError):
    """Raised when a benchmark can't produce a forecast for the requested
    origin/horizon (e.g. the BoC MPR benchmark has no published forecast for
    this origin date, or a window benchmark has too little history).

    The runner catches this per (origin, horizon) and logs a skipped row
    instead of failing the whole backtest - consistent with "adjusts based on
    range of available data."
    """


# --------------------------------------------------------------------------
# Seasonal random walk
# --------------------------------------------------------------------------


@dataclass
class _SeasonalRandomWalkFitted:
    values: np.ndarray  # training values, chronological, values[-1] = most recent
    season: int

    def forecast(self, horizon: int) -> np.ndarray:
        n = len(self.values)
        out = np.empty(horizon, dtype=float)
        for i, h in enumerate(range(1, horizon + 1)):
            k = -(-h // self.season)  # ceil(h / season)
            idx = n - 1 + h - k * self.season
            out[i] = self.values[idx]
        return out


@BENCHMARK_REGISTRY.register("random_walk_seasonal")
def fit_seasonal_random_walk(train: pd.DataFrame, target: str, season: int = 4, **_):
    values = train[target].to_numpy(dtype=float)
    if len(values) < season:
        raise BenchmarkDataUnavailable(
            f"random_walk_seasonal needs at least season={season} observations, "
            f"got {len(values)}"
        )
    # Every horizon's forecast draws from one of the last `season` observations
    # (see _SeasonalRandomWalkFitted.forecast's index arithmetic) - a NaN
    # anywhere in that pool would otherwise propagate into forecast() silently
    # instead of being reported as a proper skip.
    if np.isnan(values[-season:]).any():
        raise BenchmarkDataUnavailable(
            f"random_walk_seasonal's last {season} observations contain a NaN "
            "(interior data gap)"
        )
    return _SeasonalRandomWalkFitted(values, season)


# --------------------------------------------------------------------------
# Rolling window average
# --------------------------------------------------------------------------


@dataclass
class _RollingWindowAverageFitted:
    mean_value: float
    window_used: int

    def forecast(self, horizon: int) -> np.ndarray:
        return np.full(horizon, self.mean_value, dtype=float)


@BENCHMARK_REGISTRY.register("rolling_window_average")
def fit_rolling_window_average(train: pd.DataFrame, target: str, window: int = 20, **_):
    values = train[target].to_numpy(dtype=float)
    if len(values) == 0:
        raise BenchmarkDataUnavailable("rolling_window_average needs at least 1 observation")
    window_used = min(window, len(values))
    window_values = values[-window_used:]
    if np.isnan(window_values).any():
        raise BenchmarkDataUnavailable(
            f"rolling_window_average's last {window_used} observations contain a NaN "
            "(interior data gap)"
        )
    return _RollingWindowAverageFitted(float(window_values.mean()), window_used)


# --------------------------------------------------------------------------
# AR(p)
# --------------------------------------------------------------------------


@dataclass
class _ARPFitted:
    results: object  # statsmodels AutoRegResultsWrapper

    def forecast(self, horizon: int) -> np.ndarray:
        return np.asarray(self.results.forecast(steps=horizon), dtype=float)


@BENCHMARK_REGISTRY.register("ar_p")
def fit_ar_p(train: pd.DataFrame, target: str, ar_lags: int = 4, **_):
    values = train[target].to_numpy(dtype=float)
    if len(values) <= ar_lags:
        raise BenchmarkDataUnavailable(
            f"ar_p needs more than ar_lags={ar_lags} observations, got {len(values)}"
        )
    results = AutoReg(values, lags=ar_lags).fit()
    return _ARPFitted(results)


# --------------------------------------------------------------------------
# Bank of Canada MPR forecasts
# --------------------------------------------------------------------------


@dataclass
class _BoCMPRFitted:
    origin_date: pd.Timestamp
    forecasts: dict[int, float]  # "steps after train_end" -> forecast value (see fit_boc_mpr)
    embargo: int = 0

    def forecast(self, horizon: int) -> np.ndarray:
        # h <= embargo would mean "before the true forecast origin", which an
        # MPR forecast never covers - that portion is exactly what
        # backtesting.py's raw_forecast[embargo:] slice discards, so only the
        # h > embargo portion (the real, re-keyed MPR horizons) needs to
        # actually be present.
        missing = [h for h in range(self.embargo + 1, horizon + 1) if h not in self.forecasts]
        if missing:
            raise BenchmarkDataUnavailable(
                f"no BoC MPR forecast for origin {self.origin_date.date()}, "
                f"horizon(s) {missing}"
            )
        return np.array([self.forecasts.get(h, 0.0) for h in range(1, horizon + 1)], dtype=float)


@lru_cache(maxsize=8)
def _load_mpr_table(path: str) -> pd.DataFrame:
    """Load & cache data/raw/boc_mpr_forecasts.csv.

    Expected schema: columns `origin_date`, `horizon`, `forecast_value`. See
    MANUAL.md for how the team should populate this file. Missing file is not
    an error here - fit_boc_mpr turns an empty table into per-origin
    BenchmarkDataUnavailable errors, which the runner logs as skips.
    """
    p = Path(path)
    if not p.exists():
        return pd.DataFrame(columns=["origin_date", "horizon", "forecast_value"])
    df = pd.read_csv(p)
    df["origin_date"] = pd.to_datetime(df["origin_date"])
    return df


@BENCHMARK_REGISTRY.register("boc_mpr")
def fit_boc_mpr(
    train: pd.DataFrame, target: str, embargo: int = 0, mpr_path: Path = DEFAULT_MPR_PATH, **_
):
    # Unlike every other benchmark, an MPR forecast is anchored to a real
    # publication date, not to train_df's own content - so under embargo,
    # train.index[-1] (train_end - 1) is `embargo` quarters *before* the true
    # forecast origin, not the origin itself. Recover the true origin by
    # shifting forward, then re-key the looked-up {horizon: value} dict by
    # +embargo so `.forecast(h)` still means "h steps after train_end" - the
    # same convention every other benchmark/model follows, which is what lets
    # backtesting.py's uniform forecast(embargo + max_h)[embargo:] slicing
    # work here too with no special-casing.
    origin_date = pd.Timestamp(train.index[-1]) + pd.DateOffset(months=3 * embargo)
    table = _load_mpr_table(str(mpr_path))
    sub = table.loc[table["origin_date"] == origin_date]
    forecasts = {h + embargo: v for h, v in zip(sub["horizon"].astype(int), sub["forecast_value"].astype(float))}
    return _BoCMPRFitted(origin_date, forecasts, embargo)
