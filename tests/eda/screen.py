"""Variable screening: does a candidate series earn a slot in the model, and in
what form?

This module is the public face of the ``eda`` package. The work is split
across the modules below; import from here and you need not care which.

    variable       Variable dataclass; loaders from Valet, StatCan, CSV; shortlist
    series         frequency inference and alignment; the named transforms
    diagnostics    coverage, moments, stationarity, seasonality, persistence,
                   outliers, structural breaks
    relationships  lead/lag, Granger, rolling correlation, predictive regression,
                   out-of-sample gain; redundancy against the shortlist
    verdict        transform choice and the keep/drop recommendation
    analyze        orchestration; load_targets for batch runs
    figures        the eight diagnostic charts
    report         report.md and summary.json
    cli            python -m eda
    config         every threshold and constant, in one place

Command line
------------
    python -m eda valet V39079 --start 2000-01-01
    python -m eda statcan v65201210 --targets cpi,rate
    python -m eda csv data/raw/x.csv --column starts --date-col REF_DATE

Python
------
    from eda import screen
    var = screen.from_valet("FXUSDCAD", start="2000-01-01")
    result = screen.analyze(var)
    print(result["verdict"]["recommended_transform"])

Batch
-----
    targets, skipped = screen.load_targets(["cpi", "rate"])
    for var in candidates:
        result = screen.analyze(var, targets=targets)
        screen.save(result, f"tests/eda/reports/{var.slug}")
"""

from __future__ import annotations

from .analyze import TargetSeries, analyze, load_targets
from .cli import build_parser, main
from .config import BREAK_DATES, REPO, SUBSAMPLES
from .diagnostics import (
    coverage,
    describe,
    describe_subsamples,
    integration_order,
    outliers,
    persistence,
    seasonality,
    stationarity,
    structural_breaks,
)
from .figures import make_figures
from .relationships import (
    cross_correlation,
    granger,
    oos_gain,
    predictive_regression,
    redundancy,
    relate,
    rolling_correlation,
)
from .report import save, write_report
from .series import (
    TRANSFORM_LABELS,
    align_frequency,
    infer_frequency,
    transform,
    transform_panel,
)
from .variable import Variable, from_csv, from_statcan, from_valet, load_shortlist
from .verdict import PRESENTATION_CONVENTION, build_verdict, choose_transform

__all__ = [
    "REPO", "BREAK_DATES", "SUBSAMPLES",
    "Variable", "from_valet", "from_statcan", "from_csv", "load_shortlist",
    "infer_frequency", "align_frequency", "TRANSFORM_LABELS", "transform", "transform_panel",
    "coverage", "describe", "describe_subsamples", "stationarity", "integration_order",
    "seasonality", "persistence", "outliers", "structural_breaks",
    "cross_correlation", "granger", "rolling_correlation", "predictive_regression",
    "oos_gain", "relate", "redundancy",
    "PRESENTATION_CONVENTION", "choose_transform", "build_verdict",
    "TargetSeries", "load_targets", "analyze",
    "make_figures", "write_report", "save",
    "build_parser", "main",
]

if __name__ == "__main__":
    raise SystemExit(main())
