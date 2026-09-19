"""VAR/BVAR/SVAR/VARX model testing framework.

Forecasts Total CPI 8 quarters ahead and backtests candidate specs against a
fixed slate of naive benchmarks, logging every result to one running CSV
(results_log.csv). See MANUAL.md for usage; each submodule covers one piece:

    spec.py          ModelSpec - the strict, validated model contract
    config.py         DataConfig / RunConfig - what data & which tests to run
    data_utils.py       load/trim the input panel
    benchmarks.py         the 4 benchmark models
    metrics.py              RMSE/RMSFE, MASE, Diebold-Mariano
    backtesting.py            rolling-window backtest with embargo
    monte_carlo.py              Monte Carlo null-simulation test
    results_log.py                the CSV schema + append/read helpers
    runner.py                       orchestrates all of the above
    registry.py     generic Registry[T] used by benchmarks/metrics/test methods
"""

from .config import DataConfig, RunConfig
from .results_log import read_log, total_models_tested
from .runner import run_model_tests
from .spec import FittedModel, ModelSpec, ModelSpecError, ModelType

__all__ = [
    "DataConfig",
    "RunConfig",
    "ModelSpec",
    "ModelSpecError",
    "ModelType",
    "FittedModel",
    "run_model_tests",
    "read_log",
    "total_models_tested",
]
