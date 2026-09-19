"""Variable screening: does a candidate series earn a slot in the model?

This folder is the workspace: this README and, once it exists, the team's shortlist.
Reports go to ``reports/eda/`` at the repo root (gitignored). The code lives
in ``engine/``; ``screen`` re-exports its whole public API.

Command line::

    python -m eda valet FXUSDCAD --start 2000-01-01
    python -m eda --list-targets

Python::

    from eda import screen
    var = screen.from_valet("CPI_TRIM", start="2000-01-01")
    result = screen.analyze(var, target_keys=["gdp_m", "unemp"])

Batch (fetch the targets once, screen many candidates)::

    targets, _ = screen.load_targets()
    for var in candidates:
        screen.save(screen.analyze(var, targets=targets), f"reports/eda/{var.slug}")
"""

from . import screen  # noqa: F401
from .screen import (  # noqa: F401
    TargetSeries,
    Variable,
    analyze,
    from_csv,
    from_statcan,
    from_valet,
    load_shortlist,
    load_targets,
    save,
)
