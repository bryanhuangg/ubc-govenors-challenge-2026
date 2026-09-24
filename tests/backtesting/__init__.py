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
    engine/registry.py     generic Registry[T] used by benchmarks/metrics/test methods
    engine/bvar.py         Minnesota-prior BVAR with Cholesky identification (the SBVAR estimator)
    ideas/                 one file per candidate model idea, built on the engine

Everything a caller needs is re-exported here::

    from backtesting import ModelSpec, ModelType, DataConfig, RunConfig, run_model_tests
"""

from .engine import benchmarks, bvar, metrics, results_log  # noqa: F401  (submodules, for `from backtesting import benchmarks`)
from .engine.config import DataConfig, RunConfig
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
    "read_log",
    "total_models_tested",
    "benchmarks",
    "bvar",
    "metrics",
    "results_log",
]
