"""Variable screening: does a candidate series earn a slot in the model?

Command line::

    python -m eda valet FXUSDCAD --start 2000-01-01
    python -m eda --list-targets

Python::

    from eda import screen
    var = screen.from_valet("CPI_TRIM", start="2000-01-01")
    result = screen.analyze(var, target_keys=["gdp_m", "unemp"])
"""
