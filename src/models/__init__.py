"""Model estimators, separate from the evaluation code under tests/.

All three run in R through a subprocess (see ``_r.py``); each has a Python
module and a ``*_fit.R`` script next to it.

    bsvars.py   structural Bayesian VAR, R package bsvars (Gibbs; recursive identification)
    bvar.py     reduced-form Bayesian VAR, R package BVAR (Minnesota prior, estimated tightness)
    svar.py     least-squares VAR / Cholesky SVAR, R package vars (the unshrunk baseline)

Each exposes ``fit(data, lags, ...)`` for notebooks and ``make_fit(...)``
returning the ``fit(train_df)`` callable a ``backtesting.ModelSpec`` wraps.
Nothing here imports from ``backtesting``.

R side: ``install.packages(c("bsvars", "BVAR", "vars"))``.
"""
