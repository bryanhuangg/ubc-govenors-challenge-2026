"""Monte Carlo null-simulation test.

Simulates synthetic target series from a null process (random walk or AR(p),
fit on the real data, residual-bootstrapped) and re-runs the candidate spec
against many synthetic draws, per the Backtesting Field Guide's §V "could
chance alone explain this edge?" test.

Compute-cost note: this is the most expensive test method the framework
ships with (n_draws x one fit/forecast per draw). To keep it tractable by
default, each draw uses a single fixed train/holdout split (train on
everything but the last max(horizons) quarters) rather than a full rolling
backtest per draw - `run_rolling_backtest` already covers the walk-forward
case for the real data. Only the target series is replaced by the null
simulation; any other endogenous/exogenous variables a spec uses are held at
their observed historical values, since a joint DGP for every variable is out
of scope for v1.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from statsmodels.tsa.ar_model import AutoReg

from .config import RunConfig
from .spec import ModelSpec

TEST_METHOD_NAME = "monte_carlo"


class MonteCarloError(RuntimeError):
    """Raised when the null process can't be fit or the candidate spec can't
    be evaluated on the real fixed split at all (not just skipped folds)."""


@dataclass
class MonteCarloResult:
    horizons: tuple[int, ...]
    null_process: str
    n_draws: int
    n_draws_fitted: int
    real_errors: dict[int, float]  # horizon -> real-data error on the fixed holdout split
    null_errors: dict[int, np.ndarray]  # horizon -> errors, one per successful draw

    def real_pooled_errors(self) -> np.ndarray:
        return np.array(list(self.real_errors.values()))

    def null_pooled_errors(self) -> np.ndarray:
        arrays = [e for e in self.null_errors.values() if e.size]
        return np.concatenate(arrays) if arrays else np.array([])


def run_monte_carlo_test(
    spec: ModelSpec,
    panel: pd.DataFrame,
    config: RunConfig,
    seed: int | None = None,
) -> MonteCarloResult:
    target = spec.target
    horizons = config.horizons
    max_h = max(horizons)
    y = panel[target].to_numpy(dtype=float)
    if len(y) <= max_h + 1:
        raise MonteCarloError(
            f"need more than max(horizons)+1={max_h + 1} observations for the "
            f"Monte Carlo fixed split, got {len(y)}"
        )

    rng = np.random.default_rng(seed)

    # --- real-data fixed split -------------------------------------------------
    train_df = panel.iloc[:-max_h]
    actual = y[-max_h:]
    try:
        fitted = spec.fit(train_df)
        forecast = np.asarray(fitted.forecast(max_h), dtype=float)
    except Exception as exc:
        raise MonteCarloError(f"candidate spec failed to fit/forecast on real data: {exc}") from exc
    real_errors = {h: float(actual[h - 1] - forecast[h - 1]) for h in horizons}

    # --- null-process simulation ------------------------------------------------
    if config.mc_null == "random_walk":
        simulate_one = lambda: _simulate_random_walk(y, rng)
    elif config.mc_null == "ar_p":
        try:
            simulate_one = _fit_ar_simulator(y, config.ar_lags, rng)
        except MonteCarloError:
            raise
        except Exception as exc:
            # _fit_ar_simulator fits an AutoReg eagerly (not lazily inside the
            # returned closure), so a numerical failure here (e.g. statsmodels'
            # MissingDataError on an interior NaN, or a near-singular window)
            # must be caught explicitly - otherwise it propagates uncaught all
            # the way through run_model_tests and can wipe out rows other test
            # methods already produced for this model (see runner.py).
            raise MonteCarloError(f"failed to fit ar_p null process: {exc}") from exc
    else:  # guarded by RunConfig.__post_init__, but keep this explicit
        raise MonteCarloError(f"unknown mc_null: {config.mc_null!r}")

    null_error_lists: dict[int, list[float]] = {h: [] for h in horizons}
    n_fitted = 0
    for _ in range(config.mc_draws):
        sim_y = simulate_one()
        sim_panel = panel.copy()
        sim_panel[target] = sim_y

        sim_train = sim_panel.iloc[:-max_h]
        sim_actual = sim_y[-max_h:]
        try:
            sim_fitted = spec.fit(sim_train)
            sim_forecast = np.asarray(sim_fitted.forecast(max_h), dtype=float)
        except Exception:
            continue  # this draw is skipped, not fatal to the whole test

        n_fitted += 1
        for h in horizons:
            null_error_lists[h].append(sim_actual[h - 1] - sim_forecast[h - 1])

    return MonteCarloResult(
        horizons=horizons,
        null_process=config.mc_null,
        n_draws=config.mc_draws,
        n_draws_fitted=n_fitted,
        real_errors=real_errors,
        null_errors={h: np.array(v) for h, v in null_error_lists.items()},
    )


def _simulate_random_walk(y: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    diffs = np.diff(y)
    steps = rng.choice(diffs, size=len(y) - 1, replace=True)
    sim = np.empty_like(y)
    sim[0] = y[0]
    sim[1:] = y[0] + np.cumsum(steps)
    return sim


def _fit_ar_simulator(y: np.ndarray, ar_lags: int, rng: np.random.Generator):
    if len(y) <= ar_lags:
        raise MonteCarloError(
            f"ar_p null needs more than ar_lags={ar_lags} observations, got {len(y)}"
        )
    results = AutoReg(y, lags=ar_lags).fit()
    params = np.asarray(results.params, dtype=float)  # [const, phi_1, ..., phi_p]
    const, phis = params[0], params[1:]
    resid = np.asarray(results.resid, dtype=float)

    def _simulate() -> np.ndarray:
        sim = np.empty_like(y)
        sim[:ar_lags] = y[:ar_lags]
        boot_resid = rng.choice(resid, size=len(y) - ar_lags, replace=True)
        for t in range(ar_lags, len(y)):
            lagged = sim[t - ar_lags : t][::-1]  # most recent lag first
            sim[t] = const + np.dot(phis, lagged) + boot_resid[t - ar_lags]
        return sim

    return _simulate
