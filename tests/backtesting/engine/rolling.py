"""Rolling-window walk-forward backtest with an embargo.

Walk-forward (not expanding-window - the only variant the framework runs):
slide a fixed-size training window forward through the panel, refit the
candidate spec and every configured benchmark at each origin, forecast every
configured horizon, and record the resulting errors. This is the workhorse
test method from the Backtesting Field Guide's §I/§II.

The "embargo" drops the most recent `embargo` quarters immediately before
each forecast origin from the *training* set (the origin used to define the
forecast horizons is unaffected) - a cheap guard against near-real-time
revision leakage, on top of the framework's overall policy of backtesting
against revised/available data.

This module only produces raw paired (actual, forecast) errors; turning those
into RMSE/RMSFE/MASE/DM numbers and CSV rows is runner.py's job, using
metrics.py.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from .benchmarks import BENCHMARK_REGISTRY, BenchmarkDataUnavailable
from .config import RunConfig
from .data_utils import data_range_quarters, effective_window
from .spec import ModelSpec

TEST_METHOD_NAME = "rolling_backtest"


@dataclass
class BacktestResult:
    horizons: tuple[int, ...]
    window_used: int
    embargo: int
    n_folds_attempted: int
    n_folds_fitted: int
    model_origins: list[int]  # fold origins where the model fit succeeded
    model_errors: dict[int, np.ndarray]  # horizon -> errors, aligned with model_origins
    benchmark_origins: dict[str, list[int]]  # benchmark -> fold origins it succeeded on
    benchmark_errors: dict[str, dict[int, np.ndarray]]  # benchmark -> horizon -> errors
    benchmark_skipped: dict[str, int] = field(default_factory=dict)  # -> BenchmarkDataUnavailable count
    benchmark_errored: dict[str, int] = field(default_factory=dict)  # -> other exception count

    def model_pooled_errors(self) -> np.ndarray:
        """All model errors across every horizon, pooled - used for the
        horizon=0 "RMSE" (all-horizons) row (see README.md's schema section).
        """
        arrays = [e for e in self.model_errors.values() if e.size]
        return np.concatenate(arrays) if arrays else np.array([])

    def benchmark_pooled_errors(self, name: str) -> np.ndarray:
        arrays = [e for e in self.benchmark_errors.get(name, {}).values() if e.size]
        return np.concatenate(arrays) if arrays else np.array([])

    def paired_errors(self, benchmark_name: str, horizon: int) -> tuple[np.ndarray, np.ndarray]:
        """Model vs. benchmark errors at one horizon, aligned to the fold
        origins both succeeded on - required for a valid DM test, since the
        model and a given benchmark can skip different folds independently.
        """
        model_map = dict(zip(self.model_origins, self.model_errors[horizon]))
        bench_map = dict(zip(self.benchmark_origins.get(benchmark_name, []), self.benchmark_errors[benchmark_name][horizon]))
        common = sorted(set(model_map) & set(bench_map))
        model_arr = np.array([model_map[o] for o in common])
        bench_arr = np.array([bench_map[o] for o in common])
        return model_arr, bench_arr


def run_rolling_backtest(spec: ModelSpec, panel: pd.DataFrame, config: RunConfig) -> BacktestResult:
    target = spec.target
    horizons = config.horizons
    max_h = max(horizons)
    n = data_range_quarters(panel)
    window = effective_window(config.window, n)
    embargo = config.embargo

    model_origins: list[int] = []
    model_error_lists: dict[int, list[float]] = {h: [] for h in horizons}
    bench_origins: dict[str, list[int]] = {name: [] for name in config.benchmarks}
    bench_error_lists: dict[str, dict[int, list[float]]] = {
        name: {h: [] for h in horizons} for name in config.benchmarks
    }
    bench_skipped: dict[str, int] = {name: 0 for name in config.benchmarks}
    bench_errored: dict[str, int] = {name: 0 for name in config.benchmarks}

    first_origin = window + embargo - 1
    last_origin = n - 1 - max_h
    origins = list(range(first_origin, last_origin + 1, config.step))

    # Every fit (candidate + benchmarks) is asked for `embargo + max_h` steps,
    # then the first `embargo` elements are discarded. A fit's forecast(k) is
    # always anchored to the last row of the training data it was given
    # (train_end = origin - embargo), so array position h-1 of the RAW
    # forecast is h steps after train_end, i.e. (h - embargo) steps after the
    # true origin. Slicing off the first `embargo` elements re-aligns index
    # h-1 with true horizon h from the true origin - the same origin
    # `actual_path` is built from - regardless of embargo. See README.md §6.
    forecast_steps = embargo + max_h

    n_folds_fitted = 0
    for origin in origins:
        train_end = origin - embargo + 1
        train_start = train_end - window
        if train_start < 0:
            continue

        train_df = panel.iloc[train_start:train_end]
        actual_path = panel[target].iloc[origin + 1 : origin + 1 + max_h].to_numpy(dtype=float)
        if len(actual_path) < max_h:
            continue

        # Candidate model fit - independent of the benchmark fits below, so a
        # model failure on this fold doesn't hide the fold from benchmarks
        # that could otherwise have succeeded on it.
        try:
            fitted = spec.fit(train_df)
            raw_forecast = np.asarray(fitted.forecast(forecast_steps), dtype=float)
            forecast_path = raw_forecast[embargo:]
        except Exception:
            # A candidate model failing to fit/forecast on one fold shouldn't
            # take down the whole backtest - just skip that fold for the model.
            pass
        else:
            n_folds_fitted += 1
            model_origins.append(origin)
            for h in horizons:
                model_error_lists[h].append(actual_path[h - 1] - forecast_path[h - 1])

        # Benchmarks - attempted on every fold regardless of the model's own
        # fold-level outcome above.
        for name in config.benchmarks:
            try:
                bench_fit = BENCHMARK_REGISTRY.get(name)
                bench_fitted = bench_fit(
                    train_df,
                    target,
                    window=window,
                    ar_lags=config.ar_lags,
                    season=config.seasonal_period,
                    embargo=embargo,
                )
                raw_bench_forecast = np.asarray(bench_fitted.forecast(forecast_steps), dtype=float)
                bench_forecast = raw_bench_forecast[embargo:]
            except BenchmarkDataUnavailable:
                bench_skipped[name] += 1
                continue
            except Exception:
                # Mirror the model's own robustness policy: a numerical
                # failure (e.g. statsmodels' MissingDataError on an interior
                # NaN gap, which data_utils leaves in place on purpose)
                # shouldn't crash the whole run either - just this benchmark,
                # this fold. Tracked separately from bench_skipped so "no
                # data" and "errored" stay distinguishable in the log.
                bench_errored[name] += 1
                continue
            bench_origins[name].append(origin)
            for h in horizons:
                bench_error_lists[name][h].append(actual_path[h - 1] - bench_forecast[h - 1])

    return BacktestResult(
        horizons=horizons,
        window_used=window,
        embargo=embargo,
        n_folds_attempted=len(origins),
        n_folds_fitted=n_folds_fitted,
        model_origins=model_origins,
        model_errors={h: np.array(v) for h, v in model_error_lists.items()},
        benchmark_origins=bench_origins,
        benchmark_errors={
            name: {h: np.array(v) for h, v in per_h.items()}
            for name, per_h in bench_error_lists.items()
        },
        benchmark_skipped=bench_skipped,
        benchmark_errored=bench_errored,
    )
