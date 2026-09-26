"""Orchestration: run every block on one candidate and return one result dict.

Targets are loaded separately from the analysis so a batch run can fetch them
once and screen many candidates against the same series::

    targets, skipped = load_targets(["cpi", "rate"])
    for var in candidates:
        result = analyze(var, targets=targets)
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

import pandas as pd

from .config import MIN_OBS
from .diagnostics import (
    coverage,
    describe_subsamples,
    integration_order,
    outliers,
    persistence,
    seasonality,
    structural_breaks,
)
from .economics import economic_reading
from .relationships import redundancy, relate
from .series import TRANSFORM_LABELS, infer_frequency, transform, transform_panel
from .variable import Variable
from .verdict import build_verdict, choose_transform


@dataclass
class TargetSeries:
    """A policy target, fetched and put in presentation units, ready to compare against.

    ``error`` is set instead of ``series`` when the fetch or transform failed;
    the analysis then records the failure for that target and carries on.
    """

    key: str
    label: str
    source: str
    series: pd.Series | None = None
    error: str | None = None


def load_targets(target_keys: list[str] | None = None) -> tuple[list[TargetSeries], list[str]]:
    """Fetch the requested policy targets once. Returns (targets, skipped messages)."""
    from helpers import targets as tg

    chosen, skipped = tg.resolve(target_keys)
    out: list[TargetSeries] = []
    for t in chosen:
        try:
            raw = t.fetch()
            t_freq = infer_frequency(pd.DatetimeIndex(raw.index))
            series = transform(raw, t.transform, t_freq["periods_per_year"] or 12).dropna()
            out.append(TargetSeries(t.key, t.label, t.source, series=series))
        except Exception as e:
            out.append(TargetSeries(t.key, t.label, t.source, error=str(e)))
    return out, skipped


def analyze(var: Variable, target_keys: list[str] | None = None,
            max_lag: int = 12, horizons: list[int] | None = None,
            shortlist: pd.DataFrame | None = None, units: str = "auto",
            verbose: bool = True, targets: list[TargetSeries] | None = None,
            notes: dict | None = None) -> dict:
    """Run every block and return one nested result dictionary.

    Pass ``targets`` from :func:`load_targets` to reuse fetched target series
    across many candidates; otherwise ``target_keys`` are fetched here.
    ``notes`` defaults to ``tests/eda/variable_notes.toml`` (see ``load_notes``).
    """
    horizons = horizons or [1, 3, 6, 12]
    s = var.series.dropna().sort_index()
    s = s[~s.index.duplicated(keep="last")]
    if len(s) < MIN_OBS:
        raise ValueError(f"{var.name}: need at least {MIN_OBS} observations, have {len(s)}")

    freq = infer_frequency(pd.DatetimeIndex(s.index))
    ppy = freq["periods_per_year"] or 12
    panel = transform_panel(s, ppy)

    result: dict = {
        "variable": {
            "name": var.name,
            "series_id": var.series_id,
            "slug": var.slug,
            "source": var.source,
            "units": var.units,
            "description": var.description,
            "seasonal_adjustment": var.seasonal_adjustment,
        },
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "frequency": freq,
        "coverage": coverage(var, freq),
        "available_transforms": {k: TRANSFORM_LABELS[k] for k in panel},
    }

    _say(verbose, "  stationarity and integration order...")
    result["integration"] = integration_order(panel)
    _say(verbose, "  seasonality...")
    result["seasonality"] = seasonality(s, ppy)
    result["transform_choice"] = choose_transform(
        panel, result["integration"], result["seasonality"],
        f"{var.units} {var.description} {var.name}", units=units,
    )

    chosen = result["transform_choice"]["transform"]
    analysis_series = panel[chosen]
    result["analysis_series_name"] = chosen

    _say(verbose, "  descriptive statistics...")
    result["descriptives"] = {
        "level": describe_subsamples(s),
        chosen: describe_subsamples(analysis_series),
    }
    _say(verbose, "  persistence...")
    result["persistence"] = persistence(analysis_series, ppy)
    _say(verbose, "  outliers...")
    result["outliers"] = outliers(analysis_series)
    _say(verbose, "  structural breaks...")
    result["structural_breaks"] = structural_breaks(analysis_series, ppy)

    if targets is None:
        _say(verbose, "  fetching targets...")
        targets, skipped = load_targets(target_keys)
    else:
        skipped = []
    result["targets_skipped"] = skipped
    for msg in skipped:
        _say(verbose, f"  note: {msg}")

    result["relationships"] = {}
    for t in targets:
        _say(verbose, f"  relationship vs {t.label}...")
        if t.error is not None:
            result["relationships"][t.key] = {"target": t.label, "error": t.error}
            continue
        try:
            result["relationships"][t.key] = relate(
                analysis_series, t.series, t.label, max_lag, horizons
            )
            result["relationships"][t.key]["source"] = t.source
        except Exception as e:
            result["relationships"][t.key] = {"target": t.label, "error": str(e)}

    _say(verbose, "  redundancy vs shortlist...")
    result["redundancy"] = redundancy(analysis_series, shortlist, var.name)

    result["verdict"] = build_verdict(result)
    result["economics"] = economic_reading(result, var.series_id, notes)
    result["_panel"] = panel
    result["_series"] = s
    result["_analysis_series"] = analysis_series
    return result


def _say(verbose: bool, msg: str) -> None:
    if verbose:
        print(msg, flush=True)
