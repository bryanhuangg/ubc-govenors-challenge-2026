"""``quick_run``: a rolling backtest for notebooks, with the per-fold errors kept.

``run_model_tests`` is the full slate and writes only aggregate rows. A
notebook comparing many variants wants two more things: the raw error of
every fold, so folds can be split into selection and confirmation sets
after the fact, and a log it can throw away. ``quick_run`` runs the rolling
backtest once, builds the same rows the runner would, appends them to a
scratch log by default (``reports/backtesting/quick_runs.csv``) and returns a
:class:`QuickRun` holding the rows and the long table of fold errors.

    from backtesting import quick_run
    qr = quick_run(spec, panel, window=40)
    qr.ratio("random_walk_seasonal")                       # RMSFE ratio by horizon, every fold
    qr.ratio("random_walk_seasonal", end="2019-12-31")     # selection folds only
    qr.errors                                              # origin, horizon, source, error
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from .config import DEFAULT_HORIZONS, DataConfig, RunConfig
from .data_utils import data_range_quarters, load_panel
from .results_log import DEFAULT_LOG_PATH, append_results
from .rolling import BacktestResult, run_rolling_backtest
from .spec import ModelSpec

SCRATCH_LOG = Path(DEFAULT_LOG_PATH).with_name("quick_runs.csv")
QUICK_BENCHMARKS: tuple[str, ...] = ("random_walk_seasonal", "ar_p")


@dataclass
class QuickRun:
    model_id: str
    variables: tuple[str, ...]
    window: int
    rows: pd.DataFrame  #: the log rows, as run_model_tests would write them
    errors: pd.DataFrame  #: long: origin (Timestamp), horizon, source ("model" or benchmark), error
    result: BacktestResult

    @property
    def origins(self) -> pd.DatetimeIndex:
        return pd.DatetimeIndex(sorted(self.errors["origin"].unique()))

    def _window(self, start, end) -> pd.DataFrame:
        e = self.errors
        if start is not None:
            e = e[e["origin"] >= pd.Timestamp(start)]
        if end is not None:
            e = e[e["origin"] <= pd.Timestamp(end)]
        return e

    def rmsfe(self, start=None, end=None) -> pd.DataFrame:
        """RMSFE by source (rows) and horizon (columns) over the folds whose origin lies in [start, end]."""
        e = self._window(start, end)
        return e.assign(sq=e["error"] ** 2).pivot_table(index="source", columns="horizon", values="sq").pow(0.5)

    def n_folds(self, start=None, end=None) -> int:
        e = self._window(start, end)
        return int(e[e["source"] == "model"]["origin"].nunique())

    def ratio(self, benchmark: str = "random_walk_seasonal", start=None, end=None) -> pd.Series:
        """Model RMSFE over the benchmark's, by horizon, on the folds both fitted."""
        e = self._window(start, end)
        both = e[e["source"].isin(["model", benchmark])]
        ok = both.groupby(["origin", "horizon"])["source"].nunique()
        ok = ok[ok == 2].index
        both = both.set_index(["origin", "horizon"]).loc[ok].reset_index()
        t = both.assign(sq=both["error"] ** 2).pivot_table(index="source", columns="horizon", values="sq").pow(0.5)
        return (t.loc["model"] / t.loc[benchmark]).rename("ratio")


def quick_run(
    spec: ModelSpec,
    panel: pd.DataFrame,
    *,
    window: int = 40,
    horizons: tuple[int, ...] = DEFAULT_HORIZONS,
    benchmarks: tuple[str, ...] = QUICK_BENCHMARKS,
    embargo: int = 0,
    log_path: str | Path | None = SCRATCH_LOG,
    verbose: bool = True,
) -> QuickRun:
    """Rolling backtest only; rows go to ``log_path`` (``None`` logs nothing)."""
    from .runner import rolling_backtest_rows  # local import: runner imports this module's siblings

    config = RunConfig(benchmarks=benchmarks, metrics=("RMSFE", "DM"), test_methods=("rolling_backtest",),
                       horizons=horizons, window=window, embargo=embargo)
    panel = load_panel(spec, DataConfig(panel=panel))
    data_range = data_range_quarters(panel)
    result = run_rolling_backtest(spec, panel, config)
    rows = rolling_backtest_rows(spec, panel, config, data_range, result=result)
    if log_path is not None:
        append_results(rows, path=log_path)
    if verbose:
        if result.model_origins:
            first, last = (panel.index[result.model_origins[i]].to_period("Q") for i in (0, -1))
            print(f"[quick_run] {spec.model_id}: {result.n_folds_fitted}/{result.n_folds_attempted} folds fitted, "
                  f"window {result.window_used}, origins {first}-{last}", flush=True)
        else:
            print(f"[quick_run] {spec.model_id}: no fold fitted", flush=True)
    return QuickRun(spec.model_id, tuple(spec.variables), result.window_used,
                    pd.DataFrame(rows), _errors_frame(result, panel.index), result)


def _errors_frame(result: BacktestResult, index: pd.DatetimeIndex) -> pd.DataFrame:
    recs = []
    for h in result.horizons:
        for o, e in zip(result.model_origins, result.model_errors[h]):
            recs.append((index[o], h, "model", float(e)))
        for name, origins in result.benchmark_origins.items():
            for o, e in zip(origins, result.benchmark_errors[name][h]):
                recs.append((index[o], h, name, float(e)))
    df = pd.DataFrame(recs, columns=["origin", "horizon", "source", "error"])
    df["origin"] = pd.to_datetime(df["origin"])
    return df.sort_values(["source", "origin", "horizon"]).reset_index(drop=True)


def errors_to_csv(qr: QuickRun, path: str | Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    qr.errors.to_csv(path, index=False)
    return path


def errors_from_csv(path: str | Path) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["origin"])
    df["origin"] = pd.to_datetime(df["origin"])
    return df


def ratio_from_errors(errors: pd.DataFrame, benchmark: str = "random_walk_seasonal",
                      start=None, end=None) -> pd.Series:
    """:meth:`QuickRun.ratio` for an errors table read back from disk."""
    qr = QuickRun("", (), 0, pd.DataFrame(), errors, None)  # type: ignore[arg-type]
    return qr.ratio(benchmark, start, end)


def rmsfe_from_errors(errors: pd.DataFrame, start=None, end=None) -> pd.DataFrame:
    qr = QuickRun("", (), 0, pd.DataFrame(), errors, None)  # type: ignore[arg-type]
    return qr.rmsfe(start, end)
