"""VAR/BVAR/SVAR/VARX model testing framework.

Forecasts Total CPI 8 quarters ahead and backtests candidate specs against a
fixed slate of naive benchmarks, logging every result to one running CSV
(reports/backtesting/results_log.csv, gitignored). See README.md for usage.

This folder is the workspace: the README, the worked
example and, soon, one file per candidate idea. The code lives in ``engine/``:

    engine/spec.py         ModelSpec - the strict, validated model contract
    engine/config.py       DataConfig / RunConfig - what data & which tests to run
    engine/data_utils.py   load/trim the input panel
    engine/benchmarks.py   the 4 benchmark models
    engine/metrics.py      RMSE/RMSFE, MASE, Diebold-Mariano
    engine/rolling.py      rolling-window backtest with embargo
    engine/monte_carlo.py  Monte Carlo null-simulation test
    engine/results_log.py  the CSV schema + append/read helpers
    engine/runner.py       orchestrates all of the above
    engine/quick_run.py    quick_run - rolling backtest only, per-fold errors kept, scratch log
    engine/registry.py     generic Registry[T] used by benchmarks/metrics/test methods

Everything a caller needs is re-exported here::

    from backtesting import ModelSpec, ModelType, DataConfig, RunConfig, run_model_tests, quick_run
"""

from .engine import benchmarks, metrics, results_log  # noqa: F401  (submodules, for `from backtesting import benchmarks`)
from .engine.config import DataConfig, RunConfig
from .engine.quick_run import QuickRun, errors_from_csv, errors_to_csv, quick_run, ratio_from_errors, rmsfe_from_errors
from .engine.results_log import read_log, total_models_tested
from .engine.runner import run_model_tests
from .engine.spec import FittedModel, ModelSpec, ModelSpecError, ModelType

__all__ = [
    "DataConfig",
    "RunConfig",
    "ModelSpec",
    "ModelSpecError",
    "ModelType",
    "FittedModel",
    "run_model_tests",
    "quick_run",
    "QuickRun",
    "errors_to_csv",
    "errors_from_csv",
    "ratio_from_errors",
    "rmsfe_from_errors",
    "read_log",
    "total_models_tested",
    "benchmarks",
    "metrics",
    "results_log",
]
