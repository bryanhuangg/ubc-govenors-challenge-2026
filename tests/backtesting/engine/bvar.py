"""Bayesian VAR with a Minnesota prior and recursive (Cholesky) identification.

The estimator behind the team's SBVAR. It is the conjugate
normal-inverse-Wishart BVAR written with dummy observations (Litterman 1986;
Banbura, Giannone and Reichlin 2010), so the posterior mean is one
least-squares solve and a fit takes milliseconds, which is what the rolling
backtest needs. "Structural" here means impulse responses from a Cholesky
factor of the residual covariance in a caller-chosen ordering.

Prior
-----
Each variable's own first lag is centred on ``delta`` (1 = random walk, use
well below 1 for stationary series such as inflation rates or gaps, or the
model extrapolates drifts at long horizons); every other coefficient is
centred on zero. ``lam`` is the overall tightness (smaller = more shrinkage)
and the prior standard deviation of lag ``j`` shrinks with ``j ** -decay``.

Backtesting
-----------
The framework only needs ``fit(train_df) -> object with .forecast(h)``;
:func:`make_fit` builds that callable. The first column of ``train_df`` is
the target, as the framework requires; the structural ``ordering`` is
matched by name, so it can differ from column order.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Sequence

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class MinnesotaPrior:
    lam: float = 0.1
    decay: float = 1.0
    delta: float | Mapping[str, float] = 1.0
    const_scale: float = 1e-3  # tiny dummy weight on the constant, so its prior is near flat

    @classmethod
    def from_mapping(cls, m: "MinnesotaPrior | Mapping[str, object] | None") -> "MinnesotaPrior":
        if m is None:
            return cls()
        if isinstance(m, cls):
            return m
        unknown = set(m) - set(cls.__dataclass_fields__)
        if unknown:
            raise ValueError(f"unknown prior keys {sorted(unknown)}")
        return cls(**m)  # type: ignore[arg-type]


class BVAR:
    """A fitted Minnesota-prior BVAR. See the module docstring."""

    def __init__(
        self,
        data: pd.DataFrame,
        lags: int,
        prior: MinnesotaPrior | Mapping[str, object] | None = None,
        *,
        ordering: Sequence[str] | None = None,
    ) -> None:
        y = data.to_numpy(dtype=float)
        if np.isnan(y).any():
            raise ValueError("data contains NaN; the BVAR needs a gap-free training window")
        if lags < 1:
            raise ValueError("lags must be >= 1")
        if len(y) <= lags + 2:
            raise ValueError(f"need more than lags+2={lags + 2} observations, got {len(y)}")

        self.names = list(data.columns)
        self.n, self.p = y.shape[1], lags
        self.k = self.n * lags + 1
        self.prior = MinnesotaPrior.from_mapping(prior)
        self.ordering = list(ordering) if ordering is not None else list(self.names)
        if sorted(self.ordering) != sorted(self.names):
            raise ValueError("ordering must be a permutation of the column names")

        self.y = y
        Y, X = _stack(y, lags)
        Yd, Xd = self._dummies(_ar_residual_std(y, lags))
        Ys, Xs = np.vstack([Y, Yd]), np.vstack([X, Xd])

        self.B = np.linalg.lstsq(Xs, Ys, rcond=None)[0]  # k x n: [lag1 (n), ..., lag p (n), const]
        resid = Ys - Xs @ self.B
        self.Sigma = resid.T @ resid / max(Ys.shape[0] - self.k, 1)
        self.resid = Y - X @ self.B  # actual-data residuals

    # ------------------------------------------------------------------ prior

    def _dummies(self, sig: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        n, p, pr = self.n, self.p, self.prior
        d = pr.delta
        delta = np.array([float(d.get(nm, 1.0)) for nm in self.names]) if isinstance(d, Mapping) else np.full(n, float(d))

        Yd1 = np.zeros((n * p, n))
        Yd1[:n, :] = np.diag(delta * sig) / pr.lam
        Xd1 = np.zeros((n * p, self.k))
        Xd1[:, : n * p] = np.kron(np.diag(np.arange(1, p + 1) ** pr.decay), np.diag(sig)) / pr.lam
        Yd2, Xd2 = np.diag(sig), np.zeros((n, self.k))  # prior on the residual covariance
        Yd3, Xd3 = np.zeros((1, n)), np.zeros((1, self.k))  # near-flat prior on the constant
        Xd3[0, -1] = pr.const_scale
        return np.vstack([Yd1, Yd2, Yd3]), np.vstack([Xd1, Xd2, Xd3])

    # -------------------------------------------------------------- forecasts

    def forecast_all(self, horizon: int) -> np.ndarray:
        """Posterior-mean forecast path for every variable: (horizon x n)."""
        hist = self.y[-self.p :].copy()
        out = np.empty((horizon, self.n))
        for h in range(horizon):
            x = np.concatenate([hist[::-1].ravel(), [1.0]])
            out[h] = x @ self.B
            hist = np.vstack([hist[1:], out[h]])
        return out

    def forecast(self, horizon: int, target: int | str = 0) -> np.ndarray:
        """The framework's protocol: the target variable's path, h = 1..horizon."""
        idx = self.names.index(target) if isinstance(target, str) else int(target)
        return self.forecast_all(horizon)[:, idx]

    def forecast_frame(self, horizon: int, index: pd.DatetimeIndex) -> pd.DataFrame:
        dates = pd.date_range(index[-1], periods=horizon + 1, freq="QS")[1:]
        return pd.DataFrame(self.forecast_all(horizon), index=dates, columns=self.names)

    # ------------------------------------------------------------- structure

    def impact_matrix(self) -> np.ndarray:
        """Cholesky impact matrix P (n x n): rows in data order, columns (shocks)
        in ``ordering`` order. A shock moves the variables ordered after it at
        once and those before it not at all."""
        perm = [self.names.index(nm) for nm in self.ordering]
        P = np.zeros((self.n, self.n))
        P[perm, :] = np.linalg.cholesky(self.Sigma[np.ix_(perm, perm)])
        return P

    def irf(self, horizon: int) -> np.ndarray:
        """Structural impulse responses to one-standard-deviation shocks,
        shape (horizon+1, n_vars, n_shocks); variables in data order, shocks
        in ``ordering`` order."""
        n, p = self.n, self.p
        A = np.zeros((n * p, n * p))
        A[:n, :] = self.B[: n * p, :].T
        if p > 1:
            A[n:, :-n] = np.eye(n * (p - 1))
        P = self.impact_matrix()
        out = np.empty((horizon + 1, n, n))
        Apow = np.eye(n * p)
        for h in range(horizon + 1):
            out[h] = Apow[:n, :n] @ P
            Apow = A @ Apow
        return out

    def irf_frame(self, horizon: int, shock: str) -> pd.DataFrame:
        """Responses of every variable to one named shock, indexed by horizon."""
        return pd.DataFrame(self.irf(horizon)[:, :, self.ordering.index(shock)], columns=self.names)


# ---------------------------------------------------------------------------
# Framework adapter
# ---------------------------------------------------------------------------


def make_fit(lags: int, prior: MinnesotaPrior | Mapping[str, object] | None = None, *, ordering: Sequence[str] | None = None):
    """Build the ``fit(train_df)`` callable a ModelSpec wraps. The fitted
    object's ``.forecast(h)`` returns column 0 of ``train_df``, the target."""

    def _fit(train: pd.DataFrame) -> BVAR:
        return BVAR(train, lags, prior, ordering=ordering)

    return _fit


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _stack(y: np.ndarray, p: int) -> tuple[np.ndarray, np.ndarray]:
    T, n = y.shape
    X = np.empty((T - p, n * p + 1))
    for j in range(1, p + 1):
        X[:, (j - 1) * n : j * n] = y[p - j : T - j]
    X[:, -1] = 1.0
    return y[p:], X


def _ar_residual_std(y: np.ndarray, p: int) -> np.ndarray:
    """Residual std of a univariate AR(p) per column: the scale the
    Minnesota prior is expressed in."""
    out = np.empty(y.shape[1])
    for i in range(y.shape[1]):
        Yi, Xi = _stack(y[:, [i]], p)
        r = Yi - Xi @ np.linalg.lstsq(Xi, Yi, rcond=None)[0]
        out[i] = np.sqrt((r**2).sum() / max(len(r) - Xi.shape[1], 1))
    return np.maximum(out, 1e-6 * max(np.abs(y).max(), 1.0))
