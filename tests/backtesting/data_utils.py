"""Load and trim the analysis-ready quarterly data panel a ModelSpec runs against.

This module does NOT fetch or clean raw StatCan/Valet data - that's a
data-pipeline concern the team owns separately (see
src/govchallenge/data.py for the raw fetchers). What this module expects as
input is already a quarterly panel: a DataFrame with a quarterly
DatetimeIndex and one column per named variable, or a CSV with a `date`
column plus one column per variable. Its job is to select the requested
variables, align them to a common available window, and report how many
quarters of usable history that leaves - the "data_range" the CSV log records
and the "adjusts based on range of available data" behavior the framework is
built around.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from .config import DataConfig
from .spec import ModelSpec


class DataError(ValueError):
    """Raised when the requested variables aren't available in the panel."""


def load_panel(spec: ModelSpec, config: DataConfig) -> pd.DataFrame:
    """Return the trimmed panel for `spec.all_series` (variables + exogenous).

    Reads the requested column list from `spec` rather than from a second,
    independent copy on `config` - `DataConfig` used to also carry its own
    `variables`/`exogenous`, but nothing cross-checked the two, so a VARX
    spec's exogenous columns could silently go missing from the panel. There
    is now only one place that says what a run needs: the spec itself.

    Rows outside `[config.start, config.end]` are dropped, then rows are
    trimmed to the common window where every requested series is non-null
    (i.e. no leading/trailing gaps for any variable survive).
    """
    df = _as_dataframe(config.panel)

    needed = spec.all_series
    missing = [v for v in needed if v not in df.columns]
    if missing:
        raise DataError(
            f"panel is missing requested variable(s): {missing}; "
            f"available columns: {list(df.columns)}"
        )

    df = df[list(needed)].sort_index()

    if config.start is not None:
        df = df.loc[df.index >= pd.Timestamp(config.start)]
    if config.end is not None:
        df = df.loc[df.index <= pd.Timestamp(config.end)]

    df = _trim_to_common_window(df)

    if df.empty:
        raise DataError(
            f"no overlapping non-null history for variables {needed} "
            f"in the requested date range"
        )

    return df


def data_range_quarters(df: pd.DataFrame) -> int:
    """Number of quarters of usable history in an already-loaded panel."""
    return len(df)


def effective_window(window: int, data_range: int) -> int:
    """Shrink a requested window (backtest training size, benchmark averaging
    size) to fit whatever history is actually available.

    Always leaves at least 1 observation free for a forecast origin, so a
    window request larger than the data never crashes the run - it just uses
    everything it can.
    """
    if data_range < 2:
        raise DataError(
            f"need at least 2 quarters of history to form a training window, "
            f"got data_range={data_range}"
        )
    return min(window, data_range - 1)


def _as_dataframe(panel: object) -> pd.DataFrame:
    if isinstance(panel, pd.DataFrame):
        df = panel.copy()
        if not isinstance(df.index, pd.DatetimeIndex):
            raise DataError(
                "panel DataFrame must have a DatetimeIndex; "
                f"got index of type {type(df.index).__name__}"
            )
        return df

    path = Path(panel)
    if not path.exists():
        raise DataError(f"panel path does not exist: {path}")
    df = pd.read_csv(path)
    if "date" not in df.columns:
        raise DataError(f"panel CSV {path} must have a 'date' column")
    df["date"] = pd.to_datetime(df["date"])
    return df.set_index("date").sort_index()


def _trim_to_common_window(df: pd.DataFrame) -> pd.DataFrame:
    """Drop leading/trailing rows where any requested column is null.

    Interior gaps are left as-is (a model's `fit` callable / statsmodels is
    responsible for deciding how to handle those); this only guarantees the
    reported data_range reflects a window every variable actually covers.
    """
    non_null = df.notna().all(axis=1)
    if not non_null.any():
        return df.iloc[0:0]
    first, last = non_null.idxmax(), non_null[::-1].idxmax()
    return df.loc[first:last]
