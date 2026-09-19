"""The running CSV log every framework run appends to.

One row per (model x benchmark x horizon x test method x metric), as
specified by the framework's design: no pass/fail verdict, just numbers for
the team to filter/sort. `horizon` and `run_timestamp`/`notes` are additions
beyond the originally-listed columns - `horizon` because the row grain
requires it, the other two as cheap bookkeeping for a log meant to accumulate
over weeks (see README.md's schema section for the full rationale, including
the `horizon=0` "pooled across horizons" convention and the two-row DM
convention).
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

_UNSET = object()

DEFAULT_LOG_PATH = Path(__file__).resolve().parents[3] / "reports" / "backtesting" / "results_log.csv"  # gitignored

CSV_COLUMNS = [
    "model_id",
    "variables",
    "data_range",
    "test_method",
    "benchmark",
    "horizon",
    "metric_name",
    "metric_value",
    "benchmark_value",
    "ratio_value",
    "run_timestamp",
    "notes",
]


def make_row(
    *,
    model_id: str,
    variables,
    data_range: int,
    test_method: str,
    benchmark: str,
    horizon: int,
    metric_name: str,
    metric_value: float,
    benchmark_value: float,
    notes: str = "",
    ratio_value=_UNSET,
) -> dict:
    """Build one CSV row, computing `ratio_value` and `run_timestamp` so
    runner.py doesn't have to repeat that logic at every call site.

    `ratio_value` defaults to `|metric_value / benchmark_value|` - a genuine
    "skill ratio" for point metrics like RMSFE/MASE, where <1 means "beat the
    benchmark". Pass it explicitly (e.g. NaN) for rows where that formula
    doesn't mean the same thing - the Diebold-Mariano rows are the framework's
    current example: `benchmark_value` there holds a null-hypothesis/
    significance-threshold constant, not another model's score, so the
    generic ratio would silently read like a skill ratio it isn't.
    """
    if ratio_value is _UNSET:
        if benchmark_value not in (0, None) and metric_value is not None:
            ratio_value = abs(metric_value / benchmark_value)
        else:
            ratio_value = float("nan")

    return {
        "model_id": model_id,
        "variables": "|".join(variables) if isinstance(variables, (list, tuple)) else variables,
        "data_range": data_range,
        "test_method": test_method,
        "benchmark": benchmark,
        "horizon": horizon,
        "metric_name": metric_name,
        "metric_value": metric_value,
        "benchmark_value": benchmark_value,
        "ratio_value": ratio_value,
        "run_timestamp": pd.Timestamp.utcnow().isoformat(),
        "notes": notes,
    }


def append_results(rows: list[dict], path: str | Path = DEFAULT_LOG_PATH) -> None:
    """Append rows (as produced by `make_row`) to the running CSV log,
    writing the header only if the file doesn't exist yet / is empty.
    """
    if not rows:
        return

    df = pd.DataFrame(rows)
    missing = [c for c in CSV_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"rows missing required column(s): {missing}")
    df = df[CSV_COLUMNS]

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    write_header = not path.exists() or path.stat().st_size == 0
    df.to_csv(path, mode="a", header=write_header, index=False)


def read_log(path: str | Path = DEFAULT_LOG_PATH) -> pd.DataFrame:
    path = Path(path)
    if not path.exists():
        return pd.DataFrame(columns=CSV_COLUMNS)
    return pd.read_csv(path)


def total_models_tested(path: str | Path = DEFAULT_LOG_PATH) -> int:
    """Distinct model_id values logged so far - the "track total models
    tested" requirement, derived from the log itself rather than kept as a
    separate counter that could drift out of sync.
    """
    df = read_log(path)
    if df.empty:
        return 0
    return int(df["model_id"].nunique())
