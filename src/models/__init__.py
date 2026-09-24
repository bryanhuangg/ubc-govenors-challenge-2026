"""Model estimators, separate from the evaluation code under tests/.

    bsvars.py        bridge to the R package bsvars (the SBVAR estimator)
    bsvars_fit.R     the R side of it: estimate, forecast, IRFs, write CSVs

Each estimator exposes ``make_fit(...)`` returning the ``fit(train_df)``
callable a ``backtesting.ModelSpec`` wraps, plus whatever a notebook needs
for charts. Nothing here imports from ``backtesting``.
"""
