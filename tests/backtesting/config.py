"""Run-time configuration: what data to use and how to test against it.

Kept separate from `spec.py` on purpose - a ModelSpec describes a candidate
model; DataConfig/RunConfig describe one *invocation* of the framework against
that spec, so the same spec can be re-tested under different settings without
touching the model definition.
"""

from __future__ import annotations

from dataclasses import dataclass, field

# Forecast 8 quarters ahead, per the framework's stated purpose.
DEFAULT_HORIZONS: tuple[int, ...] = tuple(range(1, 9))

# Both the rolling-window backtest's training window and the
# rolling_window_average benchmark's averaging window default to this many
# quarters (5 years) - a fixed count, not a fraction of the dataset.
DEFAULT_WINDOW_QUARTERS = 20

DEFAULT_BENCHMARKS: tuple[str, ...] = (
    "random_walk_seasonal",
    "rolling_window_average",
    "ar_p",
    "boc_mpr",
)

DEFAULT_METRICS: tuple[str, ...] = ("RMSE", "RMSFE", "MASE", "DM")

DEFAULT_TEST_METHODS: tuple[str, ...] = ("rolling_backtest", "monte_carlo")


class ConfigError(ValueError):
    """Raised when a DataConfig/RunConfig's fields are internally inconsistent."""


@dataclass(frozen=True)
class DataConfig:
    """Which data the model under test is trained/evaluated on.

    Deliberately does NOT repeat `variables`/`exogenous` - those live on the
    ModelSpec being tested (spec.all_series), and duplicating them here was
    the source of a real bug: nothing checked the two copies matched, so a
    VARX spec's exogenous columns could silently go missing from the panel.
    `data_utils.load_panel(spec, config)` reads the requested columns from
    `spec` directly - there's only ever one copy of "what variables does this
    run need."

    Parameters
    ----------
    panel:
        Either a DataFrame (quarterly DatetimeIndex, one column per variable)
        or a path to a CSV with a `date` column plus one column per variable.
        See data_utils.load_panel for the exact contract.
    start / end:
        Optional bounds (inclusive) on the date range to use, as "YYYY-QN" or
        "YYYY-MM-DD" strings. Left as None uses the full available history.
    """

    panel: object
    start: str | None = None
    end: str | None = None

    def __post_init__(self) -> None:
        if self.panel is None:
            raise ConfigError("panel must be a DataFrame or a path to a CSV")


@dataclass(frozen=True)
class RunConfig:
    """Which benchmarks/metrics/test methods to run, and their parameters.

    Parameters
    ----------
    benchmarks / metrics / test_methods:
        Names looked up in BENCHMARK_REGISTRY / METRIC_REGISTRY /
        TEST_METHOD_REGISTRY (see registry.py). Defaults to the full slate
        the framework ships with.
    horizons:
        Forecast horizons to evaluate, in quarters. Defaults to 1..8.
    window:
        Training-window size in quarters for the rolling backtest AND the
        rolling_window_average benchmark's averaging window. Both fall back
        to `min(window, data_range - 1)` when the available history is
        shorter than `window`.
    step:
        How many quarters to advance the backtest origin between folds.
    embargo:
        Quarters of training data immediately before each forecast origin to
        exclude, guarding against near-real-time revision leakage even though
        the framework otherwise backtests against revised/available data.
    mc_draws:
        Number of synthetic series drawn for the Monte Carlo null test.
    mc_null:
        Which process to simulate from for the Monte Carlo test - "random_walk"
        or "ar_p".
    seasonal_period:
        Seasonality used by the seasonal random walk benchmark and MASE's
        naive-scaling denominator. 4 for quarterly data.
    ar_lags:
        Lag order `p` for the AR(p) benchmark (independent of any candidate
        VAR spec's own `lags`).
    log_path:
        Where results are appended. Defaults to results_log.py's own default.
    """

    benchmarks: tuple[str, ...] = DEFAULT_BENCHMARKS
    metrics: tuple[str, ...] = DEFAULT_METRICS
    test_methods: tuple[str, ...] = DEFAULT_TEST_METHODS
    horizons: tuple[int, ...] = DEFAULT_HORIZONS
    window: int = DEFAULT_WINDOW_QUARTERS
    step: int = 1
    embargo: int = 0
    mc_draws: int = 200
    mc_null: str = "random_walk"
    seasonal_period: int = 4
    ar_lags: int = 4
    log_path: str | None = None

    def __post_init__(self) -> None:
        if not self.benchmarks:
            raise ConfigError("benchmarks must be non-empty")
        if not self.metrics:
            raise ConfigError("metrics must be non-empty")
        if not self.test_methods:
            raise ConfigError("test_methods must be non-empty")
        if not self.horizons or min(self.horizons) < 1:
            raise ConfigError("horizons must be non-empty positive integers")
        if self.window <= 0:
            raise ConfigError(f"window must be positive, got {self.window}")
        if self.step <= 0:
            raise ConfigError(f"step must be positive, got {self.step}")
        if self.embargo < 0:
            raise ConfigError(f"embargo must be >= 0, got {self.embargo}")
        if self.mc_draws <= 0:
            raise ConfigError(f"mc_draws must be positive, got {self.mc_draws}")
        if self.mc_null not in ("random_walk", "ar_p"):
            raise ConfigError(f"mc_null must be 'random_walk' or 'ar_p', got {self.mc_null!r}")
        if self.seasonal_period <= 0:
            raise ConfigError(f"seasonal_period must be positive, got {self.seasonal_period}")
        if self.ar_lags <= 0:
            raise ConfigError(f"ar_lags must be positive, got {self.ar_lags}")
