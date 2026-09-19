"""Validation metrics: RMSE/RMSFE, MASE, and the Diebold-Mariano test.

Each metric is registered in METRIC_REGISTRY, keyed by the name the CSV log
uses in its `metric_name` column, together with its *shape* - "pooled"
(computed once, across every configured horizon - RMSE), "per_horizon"
(RMSFE, MASE, and the default for any new point metric), or "paired" (a
comparison/significance test between the model's and a benchmark's errors
directly, not a per-side value - DM). `runner.py`'s dispatch loop reads that
shape straight from the registry - a new metric only means writing a
function and calling `register_metric("NAME", fn)` here; nothing in
runner.py has to change unless the metric genuinely needs bespoke row
handling the way DM does (see MANUAL.md §9).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Literal

import numpy as np
from scipy import stats

from .registry import Registry

MetricShape = Literal["pooled", "per_horizon", "paired"]


@dataclass(frozen=True)
class MetricSpec:
    name: str
    fn: Callable[..., object]
    shape: MetricShape


METRIC_REGISTRY: Registry = Registry("metric")


def register_metric(name: str, fn: Callable[..., object], shape: MetricShape = "per_horizon") -> None:
    """Register a metric function under `name`, declaring its row shape.

    `fn` should accept `(errors, *, train_series=None, season=4)` for a
    "pooled"/"per_horizon" metric (ignore whichever kwargs aren't needed), or
    `(errors_a, errors_b, h, ...)` for a "paired" one (see `diebold_mariano`).
    """
    METRIC_REGISTRY.register(name)(MetricSpec(name=name, fn=fn, shape=shape))


def rmse(errors, **_ignored) -> float:
    """Root mean squared error over a 1-D array of forecast/residual errors.

    Registered as both "RMSE" (shape="pooled" - across every horizon) and
    "RMSFE" (shape="per_horizon", out-of-sample) - same formula, different
    grain, declared at registration rather than guessed by the caller.
    Accepts and ignores the `train_series`/`season` kwargs runner.py passes
    to every registered metric generically, so it's interchangeable with
    metrics (like MASE) that do need them.
    """
    errors = np.asarray(errors, dtype=float)
    if errors.size == 0:
        raise ValueError("errors must be non-empty")
    if np.isnan(errors).any():
        raise ValueError(
            "errors contains NaN - a benchmark/model should raise "
            "BenchmarkDataUnavailable (or fail its fit) rather than produce a "
            "NaN forecast silently"
        )
    return float(np.sqrt(np.mean(errors**2)))


register_metric("RMSE", rmse, shape="pooled")
register_metric("RMSFE", rmse, shape="per_horizon")


def mase(errors, train_series, season: int = 4, **_ignored) -> float:
    """Mean Absolute Scaled Error (Hyndman & Koehler 2006).

    Scales mean absolute forecast error by the in-sample mean absolute error
    of a seasonal-naive one-step forecast on the training window, making it
    comparable across series of different units/scale.
    """
    errors = np.asarray(errors, dtype=float)
    train = np.asarray(train_series, dtype=float)
    if errors.size == 0:
        raise ValueError("errors must be non-empty")
    if len(train) <= season:
        raise ValueError(
            f"train_series must have more than season={season} observations, "
            f"got {len(train)}"
        )

    naive_errors = train[season:] - train[:-season]
    denom = np.mean(np.abs(naive_errors))
    if denom == 0:
        raise ValueError(
            "in-sample seasonal-naive MAE is zero (perfectly seasonal training "
            "data); MASE is undefined"
        )
    return float(np.mean(np.abs(errors)) / denom)


register_metric("MASE", mase, shape="per_horizon")


@dataclass(frozen=True)
class DMResult:
    statistic: float
    p_value: float


def diebold_mariano(errors_a, errors_b, h: int, loss: str = "squared") -> DMResult:
    """Diebold-Mariano test of equal predictive accuracy between two forecasts.

    `errors_a`/`errors_b` are paired h-step-ahead forecast errors (same
    horizon, same origins) for the candidate model and a benchmark. Uses a
    Newey-West long-run variance (lag = h-1, matching the MA(h-1)
    autocorrelation h-step errors induce) and the Harvey-Leybourne-Newbold
    (1997) small-sample correction, with a t(T-1) reference distribution.
    """
    ea = np.asarray(errors_a, dtype=float)
    eb = np.asarray(errors_b, dtype=float)
    if ea.shape != eb.shape:
        raise ValueError("errors_a and errors_b must have the same shape")
    n = ea.size
    if n < 2:
        raise ValueError("need at least 2 paired forecast errors for a DM test")
    if h < 1:
        raise ValueError(f"h must be >= 1, got {h}")

    if loss == "squared":
        d = ea**2 - eb**2
    elif loss == "absolute":
        d = np.abs(ea) - np.abs(eb)
    else:
        raise ValueError(f"loss must be 'squared' or 'absolute', got {loss!r}")

    mean_d = float(d.mean())
    var_d = _newey_west_long_run_variance(d, max_lag=max(h - 1, 0))
    if var_d <= 0:
        # Degenerate case: identical forecasts (or a numerically zero loss
        # differential) - report "no detectable difference" rather than
        # dividing by zero.
        return DMResult(statistic=0.0, p_value=1.0)

    dm_stat = mean_d / np.sqrt(var_d / n)
    correction = np.sqrt(max((n + 1 - 2 * h + h * (h - 1) / n) / n, 0.0))
    dm_stat *= correction

    p_value = float(2 * (1 - stats.t.cdf(abs(dm_stat), df=n - 1)))
    return DMResult(statistic=float(dm_stat), p_value=p_value)


register_metric("DM", diebold_mariano, shape="paired")


def _newey_west_long_run_variance(x: np.ndarray, max_lag: int) -> float:
    n = x.size
    x = x - x.mean()
    variance = float(np.sum(x * x) / n)
    for lag in range(1, max_lag + 1):
        weight = 1.0 - lag / (max_lag + 1)
        gamma = float(np.sum(x[lag:] * x[:-lag]) / n)
        variance += 2 * weight * gamma
    return variance
