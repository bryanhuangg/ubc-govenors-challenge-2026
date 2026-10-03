"""Orchestrator: ModelSpec + DataConfig + RunConfig -> CSV rows.

Ties together data_utils (load/trim the panel), rolling.py and
monte_carlo.py (produce raw forecast errors), metrics.py (turn errors into
numbers), and results_log.py (write/read the running CSV log). Test methods
and metrics are looked up in TEST_METHOD_REGISTRY / METRIC_REGISTRY - a
metric's *shape* (pooled/per_horizon/paired) is declared at its registration
site in metrics.py and read from there, so adding one doesn't require editing
this file at all unless it needs genuinely bespoke row handling the way a
paired significance test does. See README.md's "extending the framework"
section.

CSV row conventions used throughout (see README.md for the full writeup):
  - horizon=0 means "pooled across every configured horizon" (shape="pooled"
    metrics - RMSE is the framework's only one).
  - A paired significance test (shape="paired" - DM is the only one) emits
    two rows per (benchmark, horizon): metric_name="{NAME}_statistic"
    (benchmark_value=0, the null-hypothesis value) and
    metric_name="{NAME}_pvalue" (benchmark_value=0.05, the conventional
    significance threshold), both with ratio_value forced to NaN since
    `|metric_value / benchmark_value|` isn't a meaningful "skill ratio" for
    either of those.
  - If a benchmark (most likely boc_mpr) never had data available for any
    fold, one placeholder row with metric_name="DATA_UNAVAILABLE" and NaN
    values is logged instead of silently omitting that benchmark.
  - If the rolling backtest has zero valid fold origins at all (window +
    embargo + max horizon exceeds data_range), one metric_name="NO_VALID_FOLDS"
    row is logged instead of a misleading per-benchmark DATA_UNAVAILABLE row.
  - If a requested metric structurally doesn't apply to a test method (DM
    against monte_carlo - a paired time-series test doesn't fit a single
    real-data draw vs. many independent simulated draws), one
    metric_name="NOT_APPLICABLE" row is logged instead of silently omitting
    it.
  - If a whole test method raises (a bug in a candidate's `fit`, or - before
    monte_carlo.py's own fix - a null-process fit failure), one
    metric_name="TEST_METHOD_FAILED" row is logged for it and every other
    configured test method still gets to run and log its own rows.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .rolling import BacktestResult, run_rolling_backtest
from .rolling import TEST_METHOD_NAME as ROLLING_BACKTEST
from .benchmarks import BENCHMARK_REGISTRY
from .config import DataConfig, RunConfig
from .data_utils import data_range_quarters, load_panel
from .metrics import METRIC_REGISTRY
from .monte_carlo import MonteCarloResult, run_monte_carlo_test
from .monte_carlo import TEST_METHOD_NAME as MONTE_CARLO
from .registry import Registry, RegistryError
from .results_log import append_results, make_row, total_models_tested
from .spec import ModelSpec

TEST_METHOD_REGISTRY: Registry = Registry("test_method")


def run_model_tests(
    spec: ModelSpec,
    data_config: DataConfig,
    run_config: RunConfig,
    log_path: str | None = None,
) -> pd.DataFrame:
    """Run every configured test method for `spec` and append the results to
    the running CSV log. Returns the newly-appended rows as a DataFrame.
    """
    _validate_run_config(run_config)
    panel = load_panel(spec, data_config)
    data_range = data_range_quarters(panel)

    rows: list[dict] = []
    for test_method in run_config.test_methods:
        method_fn = TEST_METHOD_REGISTRY.get(test_method)
        try:
            rows.extend(method_fn(spec, panel, run_config, data_range))
        except Exception as exc:
            # A whole test method failing (e.g. a bug in the candidate spec's
            # own fit callable) must not take the OTHER test methods' rows
            # down with it - rows accumulates across every test_method and is
            # only appended once, below, so an uncaught exception here used
            # to silently discard everything collected so far.
            rows.append(
                make_row(
                    model_id=spec.model_id,
                    variables=list(spec.variables),
                    data_range=data_range,
                    test_method=test_method,
                    benchmark="",
                    horizon=0,
                    metric_name="TEST_METHOD_FAILED",
                    metric_value=float("nan"),
                    benchmark_value=float("nan"),
                    notes=f"{test_method} raised {type(exc).__name__}: {exc}",
                    ratio_value=float("nan"),
                )
            )

    path = log_path or run_config.log_path
    kwargs = {} if path is None else {"path": path}
    append_results(rows, **kwargs)

    print(
        f"[backtesting] logged {len(rows)} row(s) for "
        f"model_id={spec.model_id!r}; total distinct models tested so far: "
        f"{total_models_tested(**kwargs)}"
    )
    return pd.DataFrame(rows)


def _validate_run_config(config: RunConfig) -> None:
    """Fail fast on a typo'd benchmark/metric/test_method name, rather than
    partway through a (possibly expensive) backtest.
    """
    for name in config.benchmarks:
        if name not in BENCHMARK_REGISTRY:
            raise RegistryError(f"unknown benchmark {name!r}; available: {BENCHMARK_REGISTRY.names()}")
    for name in config.metrics:
        if name not in METRIC_REGISTRY:
            raise RegistryError(f"unknown metric {name!r}; available: {METRIC_REGISTRY.names()}")
    for name in config.test_methods:
        if name not in TEST_METHOD_REGISTRY:
            raise RegistryError(
                f"unknown test_method {name!r}; available: {TEST_METHOD_REGISTRY.names()}"
            )


# ----------------------------------------------------------------------------
# rolling_backtest -> rows
# ----------------------------------------------------------------------------


@TEST_METHOD_REGISTRY.register(ROLLING_BACKTEST)
def rolling_backtest_rows(
    spec: ModelSpec, panel: pd.DataFrame, config: RunConfig, data_range: int,
    result: BacktestResult | None = None,
) -> list[dict]:
    """Rows for one rolling backtest. ``result`` lets quick_run reuse a backtest it already ran."""
    if result is None:
        result = run_rolling_backtest(spec, panel, config)
    # MASE's (and any future scale-free metric's) denominator uses the full
    # panel's target series, not a per-fold training slice - see README.md
    # §8. It only normalizes error magnitude (never informs a forecast), but
    # it does mean the denominator isn't strictly fold-local.
    train_series = panel[spec.target].to_numpy(dtype=float)
    pooled_metrics, per_horizon_metrics, paired_metrics = _grouped_metrics(config.metrics)
    rows: list[dict] = []

    def _row(benchmark, horizon, metric_name, metric_value, benchmark_value, notes="", ratio_value=None):
        kwargs = {} if ratio_value is None else {"ratio_value": ratio_value}
        return make_row(
            model_id=spec.model_id,
            variables=list(spec.variables),
            data_range=data_range,
            test_method=ROLLING_BACKTEST,
            benchmark=benchmark,
            horizon=horizon,
            metric_name=metric_name,
            metric_value=metric_value,
            benchmark_value=benchmark_value,
            notes=notes,
            **kwargs,
        )

    if result.n_folds_attempted == 0:
        # window + embargo (+ max horizon) leaves no valid fold origin at
        # all - report that directly rather than looping through every
        # benchmark and logging N individually-misleading "benchmark: no
        # data available" rows that misdirect attention away from the real
        # (config vs. data_range) cause.
        max_h = max(config.horizons)
        rows.append(
            _row(
                "",
                0,
                "NO_VALID_FOLDS",
                float("nan"),
                float("nan"),
                notes=f"window({result.window_used}) + embargo({result.embargo}) + "
                f"max_horizon({max_h}) leaves no valid backtest origin for data_range={data_range}",
                ratio_value=float("nan"),
            )
        )
        return rows

    for name in config.benchmarks:
        model_pooled = result.model_pooled_errors()
        bench_pooled = result.benchmark_pooled_errors(name)
        # Every metric row says how many folds each side actually fitted. A
        # model that fails on hard windows is scored only on the folds it
        # survived, which flatters it; the counts make that visible in the log.
        fold_note = (
            f"folds fitted: model {result.n_folds_fitted}/{result.n_folds_attempted}, "
            f"{name} {len(result.benchmark_origins.get(name, []))}/{result.n_folds_attempted}"
        )

        if bench_pooled.size == 0:
            skipped = result.benchmark_skipped.get(name, 0)
            errored = result.benchmark_errored.get(name, 0)
            rows.append(
                _row(
                    name,
                    0,
                    "DATA_UNAVAILABLE",
                    float("nan"),
                    float("nan"),
                    notes=f"{name}: no data available for any of {result.n_folds_attempted} attempted "
                    f"fold(s) ({skipped} skipped for missing data, {errored} errored)",
                    ratio_value=float("nan"),
                )
            )
            continue

        for metric_name in pooled_metrics:
            if not model_pooled.size:
                continue
            metric_fn = METRIC_REGISTRY.get(metric_name).fn
            try:
                rows.append(
                    _row(
                        name,
                        0,
                        metric_name,
                        metric_fn(model_pooled, train_series=train_series, season=config.seasonal_period),
                        metric_fn(bench_pooled, train_series=train_series, season=config.seasonal_period),
                        notes=fold_note,
                    )
                )
            except ValueError:
                pass  # metric undefined for the pooled sample - skip quietly

        for metric_name in per_horizon_metrics:
            metric_fn = METRIC_REGISTRY.get(metric_name).fn
            for h in config.horizons:
                model_h = result.model_errors[h]
                bench_h = result.benchmark_errors[name][h]
                if model_h.size == 0 or bench_h.size == 0:
                    continue
                try:
                    model_val = metric_fn(model_h, train_series=train_series, season=config.seasonal_period)
                    bench_val = metric_fn(bench_h, train_series=train_series, season=config.seasonal_period)
                except ValueError:
                    continue  # e.g. MASE undefined for this window - skip quietly
                rows.append(_row(name, h, metric_name, model_val, bench_val, notes=fold_note))

        for metric_name in paired_metrics:
            metric_fn = METRIC_REGISTRY.get(metric_name).fn
            for h in config.horizons:
                model_paired, bench_paired = result.paired_errors(name, h)
                if model_paired.size < 2:
                    continue
                # Paired/significance-test metrics share DM's output shape:
                # an object exposing .statistic/.p_value. Emits two rows,
                # ratio_value forced to NaN since neither is a skill ratio.
                test_result = metric_fn(model_paired, bench_paired, h=h)
                paired_note = f"paired on {model_paired.size} folds both sides fitted"
                rows.append(_row(name, h, f"{metric_name}_statistic", test_result.statistic, 0.0, notes=paired_note, ratio_value=float("nan")))
                rows.append(_row(name, h, f"{metric_name}_pvalue", test_result.p_value, 0.05, notes=paired_note, ratio_value=float("nan")))

    return rows


def _grouped_metrics(metric_names) -> tuple[list[str], list[str], list[str]]:
    """Split requested metric names into (pooled, per_horizon, paired) by the
    shape declared at each one's METRIC_REGISTRY registration - see
    metrics.py's register_metric.
    """
    pooled, per_horizon, paired = [], [], []
    for name in metric_names:
        shape = METRIC_REGISTRY.get(name).shape
        {"pooled": pooled, "per_horizon": per_horizon, "paired": paired}[shape].append(name)
    return pooled, per_horizon, paired


# ----------------------------------------------------------------------------
# monte_carlo -> rows
# ----------------------------------------------------------------------------


@TEST_METHOD_REGISTRY.register(MONTE_CARLO)
def _monte_carlo_rows(
    spec: ModelSpec, panel: pd.DataFrame, config: RunConfig, data_range: int
) -> list[dict]:
    result: MonteCarloResult = run_monte_carlo_test(spec, panel, config)
    benchmark_name = f"monte_carlo_null_{result.null_process}"
    train_series = panel[spec.target].to_numpy(dtype=float)
    pooled_metrics, per_horizon_metrics, paired_metrics = _grouped_metrics(config.metrics)
    rows: list[dict] = []

    def _row(horizon, metric_name, metric_value, benchmark_value, notes="", ratio_value=None):
        kwargs = {} if ratio_value is None else {"ratio_value": ratio_value}
        return make_row(
            model_id=spec.model_id,
            variables=list(spec.variables),
            data_range=data_range,
            test_method=MONTE_CARLO,
            benchmark=benchmark_name,
            horizon=horizon,
            metric_name=metric_name,
            metric_value=metric_value,
            benchmark_value=benchmark_value,
            notes=notes,
            **kwargs,
        )

    # A paired significance test (DM) compares two *time series* of paired
    # errors at common origins - Monte Carlo only ever has one real-data
    # error per horizon against many independent *simulated* draws, not
    # paired time periods, so it structurally doesn't apply here. Report that
    # explicitly rather than silently dropping a metric the caller asked for.
    for metric_name in paired_metrics:
        rows.append(
            _row(
                0,
                "NOT_APPLICABLE",
                float("nan"),
                float("nan"),
                notes=f"{metric_name} is a paired time-series test and doesn't apply to "
                f"monte_carlo (one real-data draw vs. many independent simulated draws)",
                ratio_value=float("nan"),
            )
        )

    if result.n_draws_fitted == 0:
        rows.append(
            _row(
                0,
                "DATA_UNAVAILABLE",
                float("nan"),
                float("nan"),
                notes=f"candidate spec failed to fit on all {result.n_draws} Monte Carlo draws",
                ratio_value=float("nan"),
            )
        )
        return rows

    for metric_name in pooled_metrics:
        metric_fn = METRIC_REGISTRY.get(metric_name).fn
        try:
            rows.append(
                _row(
                    0,
                    metric_name,
                    metric_fn(result.real_pooled_errors(), train_series=train_series, season=config.seasonal_period),
                    metric_fn(result.null_pooled_errors(), train_series=train_series, season=config.seasonal_period),
                )
            )
        except ValueError:
            pass

    for metric_name in per_horizon_metrics:
        metric_fn = METRIC_REGISTRY.get(metric_name).fn
        for h in config.horizons:
            null_h = result.null_errors[h]
            if null_h.size == 0:
                continue
            real_h = np.array([result.real_errors[h]])
            try:
                real_val = metric_fn(real_h, train_series=train_series, season=config.seasonal_period)
                null_val = metric_fn(null_h, train_series=train_series, season=config.seasonal_period)
            except ValueError:
                continue
            rows.append(_row(h, metric_name, real_val, null_val))

    return rows
