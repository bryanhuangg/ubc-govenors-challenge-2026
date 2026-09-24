"""Bayesian VAR with a Minnesota prior and recursive structural identification.

The estimator behind the team's SBVAR candidates. It is a conjugate
normal-inverse-Wishart BVAR implemented with dummy observations (Litterman
1986; Banbura, Giannone and Reichlin 2010), so the posterior mean is one
least-squares solve and a fit takes milliseconds, which is what the rolling
backtest needs. "Structural" means a recursive (Cholesky) identification in
a caller-chosen ordering, giving impulse responses, variance decompositions
and own-shock scenarios on top of the forecasts.

What it does
------------
- Minnesota prior: own first lag centred on ``delta`` (1 = random walk),
  everything else on zero, tightness ``lam`` shrinking with lag ``decay``.
  Optional sum-of-coefficients (``sum_coef``) and dummy-initial-observation
  (``dummy_initial``) priors, in the Banbura et al. parametrisation where a
  larger value means a *looser* prior.
- ``lam="ml"`` picks the overall tightness on a grid by the closed-form
  marginal likelihood (Giannone, Lenza and Primiceri 2015), refit inside each
  backtest window so no future data leaks into the choice.
- ``block_exogenous``: names whose equations use only lags of the block
  itself. The small-open-economy restriction: Canadian variables do not feed
  back into world commodity prices. Estimated equation by equation with the
  same dummies, which is the exact conditional posterior mean.
- Point forecasts iterate the posterior mean. :meth:`BVAR.simulate` draws
  from the posterior predictive for fan charts.
- :meth:`BVAR.irf`, :meth:`BVAR.fevd` and :meth:`BVAR.scenario` use the
  Cholesky factor of the posterior-mean covariance in ``ordering``.

The backtesting framework only needs ``fit(train_df) -> .forecast(h)``;
:func:`make_fit` builds that callable. Sign restrictions are declared on
``ModelSpec`` but not implemented here.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Sequence

import numpy as np
import pandas as pd
from scipy.special import gammaln

DEFAULT_LAM_GRID: tuple[float, ...] = (0.05, 0.1, 0.15, 0.2, 0.3, 0.5, 1.0, 2.0)


@dataclass(frozen=True)
class MinnesotaPrior:
    """Hyperparameters of the dummy-observation Minnesota prior.

    lam:
        Overall tightness. Smaller = tighter shrinkage towards the prior mean.
        ``"ml"`` selects it from ``lam_grid`` by marginal likelihood.
    decay:
        Lag-decay exponent; the prior std of lag ``j`` scales with ``j**-decay``.
    delta:
        Prior mean of each variable's own first lag, one number for all or a
        name -> value mapping. 1 is a random walk, 0 white noise.
    sum_coef:
        Sum-of-coefficients prior tightness ``mu`` (None = off). Pulls the
        sum of a variable's own lag coefficients towards 1 (unit root).
    dummy_initial:
        Dummy-initial-observation tightness ``tau`` (None = off). Allows for
        cointegration by shrinking towards a common stochastic trend.
    const_scale:
        Tiny weight on the constant's dummy so the prior on it is near flat.
    """

    lam: float | str = 0.2
    decay: float = 1.0
    delta: float | Mapping[str, float] = 1.0
    sum_coef: float | None = None
    dummy_initial: float | None = None
    const_scale: float = 1e-3
    lam_grid: tuple[float, ...] = DEFAULT_LAM_GRID

    @classmethod
    def from_mapping(cls, m: Mapping[str, object] | None) -> "MinnesotaPrior":
        if m is None:
            return cls()
        if isinstance(m, cls):
            return m
        allowed = set(cls.__dataclass_fields__)
        unknown = set(m) - allowed
        if unknown:
            raise ValueError(f"unknown prior keys {sorted(unknown)}; allowed: {sorted(allowed)}")
        d = dict(m)
        if "lam_grid" in d:
            d["lam_grid"] = tuple(d["lam_grid"])
        return cls(**d)  # type: ignore[arg-type]


class BVAR:
    """A fitted Minnesota-prior BVAR. See the module docstring."""

    def __init__(
        self,
        data: pd.DataFrame | np.ndarray,
        lags: int,
        prior: MinnesotaPrior | Mapping[str, object] | None = None,
        *,
        names: Sequence[str] | None = None,
        ordering: Sequence[str] | None = None,
        block_exogenous: Sequence[str] = (),
    ) -> None:
        if isinstance(data, pd.DataFrame):
            names = list(data.columns) if names is None else list(names)
            y = data.to_numpy(dtype=float)
        else:
            y = np.asarray(data, dtype=float)
            names = [f"y{i}" for i in range(y.shape[1])] if names is None else list(names)
        if y.ndim != 2:
            raise ValueError("data must be two-dimensional (T x n)")
        if np.isnan(y).any():
            raise ValueError("data contains NaN; the BVAR needs a gap-free training window")
        T, n = y.shape
        if lags < 1:
            raise ValueError("lags must be >= 1")
        if T <= lags + 2:
            raise ValueError(f"need more than lags+2={lags + 2} observations, got {T}")

        self.names = names
        self.n = n
        self.p = lags
        self.k = n * lags + 1
        self.prior = MinnesotaPrior.from_mapping(prior)
        self.ordering = list(ordering) if ordering is not None else list(names)
        if sorted(self.ordering) != sorted(names):
            raise ValueError("ordering must be a permutation of the variable names")
        self.block_exogenous = tuple(block_exogenous)
        unknown = set(self.block_exogenous) - set(names)
        if unknown:
            raise ValueError(f"block_exogenous names not in data: {sorted(unknown)}")

        self.y = y
        self.Y, self.X = _stack(y, lags)  # (T-p) x n, (T-p) x k
        self.T = self.Y.shape[0]
        self.sigma_ar = _ar_residual_std(y, lags)
        self.ybar0 = y[:lags].mean(axis=0)

        if self.prior.lam == "ml":
            if self.block_exogenous:
                raise ValueError("lam='ml' is only available without block_exogenous")
            lls = {lam: self._log_ml(lam) for lam in self.prior.lam_grid}
            self.lam = max(lls, key=lls.get)
            self.log_ml_grid = lls
        else:
            self.lam = float(self.prior.lam)
            self.log_ml_grid = None

        self.Yd, self.Xd = self._dummies(self.lam)
        self._estimate()

    # ------------------------------------------------------------------ prior

    def _delta(self) -> np.ndarray:
        d = self.prior.delta
        if isinstance(d, Mapping):
            return np.array([float(d.get(nm, 1.0)) for nm in self.names])
        return np.full(self.n, float(d))

    def _dummies(self, lam: float) -> tuple[np.ndarray, np.ndarray]:
        """Dummy observations encoding the prior (Banbura et al. 2010, sec. 2)."""
        n, p, sig = self.n, self.p, self.sigma_ar
        delta = self._delta()
        eps = self.prior.const_scale

        # Minnesota: prior on lag coefficients.
        Yd1 = np.zeros((n * p, n))
        Yd1[:n, :] = np.diag(delta * sig) / lam
        Xd1 = np.zeros((n * p, self.k))
        Xd1[:, : n * p] = np.kron(np.diag(np.arange(1, p + 1) ** self.prior.decay), np.diag(sig)) / lam
        # Prior on the residual covariance.
        Yd2 = np.diag(sig)
        Xd2 = np.zeros((n, self.k))
        # Near-flat prior on the constant.
        Yd3 = np.zeros((1, n))
        Xd3 = np.zeros((1, self.k))
        Xd3[0, -1] = eps

        blocks_y, blocks_x = [Yd1, Yd2, Yd3], [Xd1, Xd2, Xd3]

        if self.prior.sum_coef is not None:
            mu = float(self.prior.sum_coef)
            Yd4 = np.diag(delta * self.ybar0) / mu
            Xd4 = np.zeros((n, self.k))
            Xd4[:, : n * p] = np.tile(np.diag(delta * self.ybar0), p) / mu
            blocks_y.append(Yd4)
            blocks_x.append(Xd4)
        if self.prior.dummy_initial is not None:
            tau = float(self.prior.dummy_initial)
            Yd5 = (delta * self.ybar0)[None, :] / tau
            Xd5 = np.zeros((1, self.k))
            Xd5[0, : n * p] = np.tile(delta * self.ybar0, p) / tau
            Xd5[0, -1] = 1.0 / tau
            blocks_y.append(Yd5)
            blocks_x.append(Xd5)

        return np.vstack(blocks_y), np.vstack(blocks_x)

    def _log_ml(self, lam: float) -> float:
        """Log marginal likelihood of the data under the prior implied by
        the dummies (Giannone, Lenza and Primiceri 2015, eq. A.1 style)."""
        Yd, Xd = self._dummies(lam)
        Ys, Xs = np.vstack([self.Y, Yd]), np.vstack([self.X, Xd])
        n, k, T = self.n, self.k, self.T
        Td, Ts = Yd.shape[0], Ys.shape[0]

        def _ss(Yy, Xx):
            B = np.linalg.lstsq(Xx, Yy, rcond=None)[0]
            R = Yy - Xx @ B
            return R.T @ R

        Sd, Ss = _ss(Yd, Xd), _ss(Ys, Xs)
        ld_xd = np.linalg.slogdet(Xd.T @ Xd)[1]
        ld_xs = np.linalg.slogdet(Xs.T @ Xs)[1]
        ld_sd = np.linalg.slogdet(Sd)[1]
        ld_ss = np.linalg.slogdet(Ss)[1]
        return float(
            -0.5 * n * T * np.log(np.pi)
            + _mv_gammaln(n, 0.5 * (Ts - k))
            - _mv_gammaln(n, 0.5 * (Td - k))
            + 0.5 * n * (ld_xd - ld_xs)
            + 0.5 * (Td - k) * ld_sd
            - 0.5 * (Ts - k) * ld_ss
        )

    # -------------------------------------------------------------- posterior

    def _estimate(self) -> None:
        Ys, Xs = np.vstack([self.Y, self.Yd]), np.vstack([self.X, self.Xd])
        n, p, k = self.n, self.p, self.k
        XtX = Xs.T @ Xs
        self.XtX_inv = np.linalg.inv(XtX)

        if not self.block_exogenous:
            B = self.XtX_inv @ Xs.T @ Ys
        else:
            B = np.zeros((k, n))
            block = [self.names.index(nm) for nm in self.block_exogenous]
            allowed_block = [j * n + i for j in range(p) for i in block] + [k - 1]
            for eq in range(n):
                cols = allowed_block if eq in block else list(range(k))
                Xr = Xs[:, cols]
                B[cols, eq] = np.linalg.lstsq(Xr, Ys[:, eq], rcond=None)[0]

        self.B = B  # k x n : rows = [lag1 (n), ..., lag p (n), const]
        resid_all = Ys - Xs @ B
        self.nu = Ys.shape[0] - k  # inverse-Wishart degrees of freedom
        self.S = resid_all.T @ resid_all  # inverse-Wishart scale
        self.Sigma = self.S / max(self.nu - n - 1, 1)  # posterior mean covariance
        self.resid = self.Y - self.X @ B  # actual-data residuals only

    # -------------------------------------------------------------- forecasts

    def _step(self, hist: np.ndarray) -> np.ndarray:
        """One-step-ahead mean given ``hist`` (p x n, oldest first)."""
        x = np.concatenate([hist[::-1].ravel(), [1.0]])
        return x @ self.B

    def forecast_all(self, horizon: int) -> np.ndarray:
        """Posterior-mean forecast path for every variable: (horizon x n)."""
        hist = self.y[-self.p :].copy()
        out = np.empty((horizon, self.n))
        for h in range(horizon):
            nxt = self._step(hist)
            out[h] = nxt
            hist = np.vstack([hist[1:], nxt])
        return out

    def forecast(self, horizon: int, target: int | str = 0) -> np.ndarray:
        """The framework's protocol: the target variable's path, h = 1..horizon."""
        idx = self.names.index(target) if isinstance(target, str) else int(target)
        return self.forecast_all(horizon)[:, idx]

    def forecast_frame(self, horizon: int, index: pd.DatetimeIndex | None = None) -> pd.DataFrame:
        """forecast_all as a DataFrame, dated by quarter if ``index`` (the
        training index) is given."""
        f = self.forecast_all(horizon)
        if index is not None:
            dates = pd.date_range(index[-1], periods=horizon + 1, freq="QS")[1:]
            return pd.DataFrame(f, index=dates, columns=self.names)
        return pd.DataFrame(f, columns=self.names)

    def simulate(self, horizon: int, n_draws: int = 1000, rng: np.random.Generator | int | None = None) -> np.ndarray:
        """Posterior predictive draws, shape (n_draws, horizon, n).

        Draws Sigma from its inverse-Wishart posterior, B from its
        conditional matrix normal, then simulates Gaussian shocks. With
        ``block_exogenous`` the coefficient draw ignores the zero
        restrictions (approximate); the point forecast does not.
        """
        rng = np.random.default_rng(rng)
        n, k, p = self.n, self.k, self.p
        L_x = np.linalg.cholesky(self.XtX_inv + 1e-12 * np.eye(k))
        S_inv = np.linalg.inv(self.S)
        out = np.empty((n_draws, horizon, n))
        for d in range(n_draws):
            # Sigma ~ IW(S, nu)  <=>  Sigma^{-1} ~ Wishart(S^{-1}, nu)
            W = _wishart(S_inv, self.nu, rng)
            Sigma = np.linalg.inv(W)
            L_s = np.linalg.cholesky(Sigma)
            B = self.B + L_x @ rng.standard_normal((k, n)) @ L_s.T
            hist = self.y[-p:].copy()
            for h in range(horizon):
                x = np.concatenate([hist[::-1].ravel(), [1.0]])
                nxt = x @ B + L_s @ rng.standard_normal(n)
                out[d, h] = nxt
                hist = np.vstack([hist[1:], nxt])
        return out

    # ------------------------------------------------------------- structure

    def companion(self) -> np.ndarray:
        n, p = self.n, self.p
        A = np.zeros((n * p, n * p))
        A[:n, :] = self.B[: n * p, :].T
        if p > 1:
            A[n:, :-n] = np.eye(n * (p - 1))
        return A

    def impact_matrix(self) -> np.ndarray:
        """Cholesky impact matrix P (n x n) in *data* order, identified in
        ``self.ordering``: shock j (a column, in ordering order) moves the
        variables it is ordered before at once, and those before it not at all."""
        perm = [self.names.index(nm) for nm in self.ordering]
        Sig = self.Sigma[np.ix_(perm, perm)]
        P_ord = np.linalg.cholesky(Sig)
        P = np.zeros_like(P_ord)
        P[perm, :] = P_ord  # rows back to data order; columns stay in ordering order
        return P

    def irf(self, horizon: int) -> np.ndarray:
        """Structural impulse responses, shape (horizon+1, n_vars, n_shocks).

        Variables are in data order (``self.names``); shocks are in
        ``self.ordering`` order and sized one standard deviation.
        """
        n, p = self.n, self.p
        P = self.impact_matrix()
        A = self.companion()
        out = np.empty((horizon + 1, n, n))
        Apow = np.eye(n * p)
        for h in range(horizon + 1):
            out[h] = Apow[:n, :n] @ P
            Apow = A @ Apow
        return out

    def irf_frame(self, horizon: int, shock: str) -> pd.DataFrame:
        """Responses of every variable to one named shock, indexed by horizon."""
        j = self.ordering.index(shock)
        return pd.DataFrame(self.irf(horizon)[:, :, j], columns=self.names)

    def irf_draws(self, horizon: int, n_draws: int = 500, rng: np.random.Generator | int | None = None) -> np.ndarray:
        """Posterior draws of the structural IRFs, shape (n_draws, horizon+1, n_vars, n_shocks),
        for credible bands. Same approximation note as :meth:`simulate`."""
        rng = np.random.default_rng(rng)
        n, k, p = self.n, self.k, self.p
        L_x = np.linalg.cholesky(self.XtX_inv + 1e-12 * np.eye(k))
        S_inv = np.linalg.inv(self.S)
        perm = [self.names.index(nm) for nm in self.ordering]
        out = np.empty((n_draws, horizon + 1, n, n))
        for d in range(n_draws):
            Sigma = np.linalg.inv(_wishart(S_inv, self.nu, rng))
            L_s = np.linalg.cholesky(Sigma)
            B = self.B + L_x @ rng.standard_normal((k, n)) @ L_s.T
            P = np.zeros((n, n))
            P[perm, :] = np.linalg.cholesky(Sigma[np.ix_(perm, perm)])
            A = np.zeros((n * p, n * p))
            A[:n, :] = B[: n * p, :].T
            if p > 1:
                A[n:, :-n] = np.eye(n * (p - 1))
            Apow = np.eye(n * p)
            for h in range(horizon + 1):
                out[d, h] = Apow[:n, :n] @ P
                Apow = A @ Apow
        return out

    def fevd(self, horizon: int) -> np.ndarray:
        """Forecast error variance decomposition, shape (horizon, n_vars, n_shocks),
        rows summing to one across shocks."""
        ir = self.irf(horizon - 1)  # h = 0..horizon-1
        contrib = np.cumsum(ir**2, axis=0)
        total = contrib.sum(axis=2, keepdims=True)
        return contrib / total

    def fevd_frame(self, horizon: int, variable: str) -> pd.DataFrame:
        i = self.names.index(variable)
        return pd.DataFrame(self.fevd(horizon)[:, i, :], columns=self.ordering, index=range(1, horizon + 1))

    def scenario(self, horizon: int, paths: Mapping[str, Sequence[float]]) -> pd.DataFrame:
        """Conditional forecast where the named variables follow given paths,
        delivered by their *own* structural shocks only (all other shocks zero).

        ``paths`` maps variable name -> sequence of length ``horizon`` of
        values in model units. Returns the full (horizon x n) path. The gap
        between this and :meth:`forecast_all` is the scenario's effect.
        """
        P = self.impact_matrix()  # data-order rows, ordering-order columns
        cond_vars = list(paths)
        rows = [self.names.index(v) for v in cond_vars]
        cols = [self.ordering.index(v) for v in cond_vars]
        Pcc = P[np.ix_(rows, cols)]
        target = np.column_stack([np.asarray(paths[v], dtype=float) for v in cond_vars])
        if target.shape[0] != horizon:
            raise ValueError("every path must have length == horizon")
        hist = self.y[-self.p :].copy()
        out = np.empty((horizon, self.n))
        for h in range(horizon):
            base = self._step(hist)
            eps = np.linalg.solve(Pcc, target[h] - base[rows])
            nxt = base + P[:, cols] @ eps
            out[h] = nxt
            hist = np.vstack([hist[1:], nxt])
        return pd.DataFrame(out, columns=self.names)

    # ------------------------------------------------------------ reporting

    def summary(self) -> dict:
        return {
            "n_vars": self.n, "lags": self.p, "T_effective": self.T, "lam": self.lam,
            "decay": self.prior.decay, "sum_coef": self.prior.sum_coef,
            "dummy_initial": self.prior.dummy_initial, "ordering": self.ordering,
            "block_exogenous": list(self.block_exogenous),
            "log_ml_grid": self.log_ml_grid,
        }


# ---------------------------------------------------------------------------
# Framework adapter
# ---------------------------------------------------------------------------


class FittedBVAR:
    """What ``make_fit`` returns: wraps a BVAR so ``.forecast(h)`` gives the
    target (first) column, as the backtester's FittedModel protocol wants,
    while keeping the full model reachable as ``.model``."""

    def __init__(self, model: BVAR, target_col: int = 0):
        self.model = model
        self.target_col = target_col

    def forecast(self, horizon: int) -> np.ndarray:
        return self.model.forecast(horizon, self.target_col)


def make_fit(
    lags: int,
    prior: MinnesotaPrior | Mapping[str, object] | None = None,
    *,
    ordering: Sequence[str] | None = None,
    block_exogenous: Sequence[str] = (),
):
    """Build the ``fit(train_df) -> FittedModel`` callable a ModelSpec wraps.

    ``ordering``/``block_exogenous`` are matched to ``train_df`` columns by
    name, so the caller's structural ordering can differ from the column
    order the backtester imposes (target first).
    """

    def _fit(train: pd.DataFrame) -> FittedBVAR:
        model = BVAR(train, lags, prior, ordering=ordering, block_exogenous=block_exogenous)
        return FittedBVAR(model, target_col=0)

    return _fit


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _stack(y: np.ndarray, p: int) -> tuple[np.ndarray, np.ndarray]:
    T, n = y.shape
    Y = y[p:]
    X = np.empty((T - p, n * p + 1))
    for j in range(1, p + 1):
        X[:, (j - 1) * n : j * n] = y[p - j : T - j]
    X[:, -1] = 1.0
    return Y, X


def _ar_residual_std(y: np.ndarray, p: int) -> np.ndarray:
    """Residual std of a univariate AR(p) with constant for each column;
    the scale the Minnesota prior is expressed in."""
    T, n = y.shape
    out = np.empty(n)
    for i in range(n):
        Yi, Xi = _stack(y[:, [i]], p)
        b = np.linalg.lstsq(Xi, Yi, rcond=None)[0]
        r = Yi - Xi @ b
        dof = max(len(r) - Xi.shape[1], 1)
        out[i] = np.sqrt((r**2).sum() / dof)
    # Guard against a constant column producing a zero scale.
    floor = 1e-6 * max(np.abs(y).max(), 1.0)
    return np.maximum(out, floor)


def _mv_gammaln(n: int, a: float) -> float:
    return 0.25 * n * (n - 1) * np.log(np.pi) + sum(gammaln(a + 0.5 * (1 - i)) for i in range(1, n + 1))


def _wishart(scale: np.ndarray, df: float, rng: np.random.Generator) -> np.ndarray:
    """One draw from Wishart(scale, df) via the Bartlett-free outer-product
    method (fine for the small n used here)."""
    n = scale.shape[0]
    L = np.linalg.cholesky(scale)
    Z = rng.standard_normal((int(np.ceil(df)), n)) @ L.T
    return Z.T @ Z
