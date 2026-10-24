"""Trigger events: how often they happen in the data and how often the model says they will.

A trigger is a yes/no event on a path. Two kinds cover the four we study:

- a **rise**: a series ends up at least ``thr`` above where it started within ``window`` quarters
  (growth picks up, the inflation risk premium jumps, the tariff rate steps up);
- a **sustained level**: a series stays at or above ``level`` for ``n`` quarters in a row (oil).

The same definitions run on history (one flag per starting quarter, from the data) and on posterior
forecast draws (one flag per draw, from ``RFitResult.draw_paths``), so the two likelihoods are
directly comparable. History flags overlap (neighbouring start quarters share most of their window),
so the effective sample is much smaller than the number of quarters.

    flags = pd.DataFrame({"GDP": rise_flags(gdp, thr), "OIL": sustained_flags(brent, 120, 8)})
    cooccurrence(flags)                                  # pairs: frequency, expected under independence, lift
    x = level_paths(hist_values, draws, k=4)             # (draws, 1 + horizon), k-quarter trailing mean
    rise_draws(x, thr, window=4, starts=[0])             # per-draw flags for a window starting now
"""

from __future__ import annotations

from itertools import combinations

import numpy as np
import pandas as pd


# --- history ------------------------------------------------------------------------------------

def rise_flags(x: pd.Series, thr: float, window: int = 4) -> pd.Series:
    """1 if the maximum of ``x`` over the next ``window`` quarters is at least ``thr`` above ``x`` now.
    NaN where the window runs past the end of the data."""
    ahead = pd.concat([x.shift(-k) for k in range(1, window + 1)], axis=1).max(axis=1, skipna=False)
    out = ((ahead - x) >= thr).astype(float)
    return out.where(ahead.notna())


def sustained_flags(x: pd.Series, level: float, n: int) -> pd.Series:
    """1 if ``x`` is at or above ``level`` in each of the next ``n`` quarters. NaN where the window runs past the data."""
    ahead = pd.concat([x.shift(-k) for k in range(1, n + 1)], axis=1)
    out = (ahead >= level).all(axis=1).astype(float)
    return out.where(ahead.notna().all(axis=1))


def change_sd(x: pd.Series, k: int = 4) -> float:
    """Standard deviation of the ``k``-quarter change in ``x``: the yardstick for "up by one standard deviation"."""
    return float(x.diff(k).std())


def cooccurrence(flags: pd.DataFrame) -> pd.DataFrame:
    """Every pair of triggers on the quarters where both are measured: each one's frequency, the pair's
    frequency, the pair's frequency if they were independent, and the lift (joint / independent)."""
    rows = []
    for a, b in combinations(flags.columns, 2):
        both = flags[[a, b]].dropna()
        pa, pb, pab = both[a].mean(), both[b].mean(), (both[a] * both[b]).mean()
        rows.append({"A": a, "B": b, "quarters": len(both), "P(A)": pa, "P(B)": pb, "P(A and B)": pab,
                     "if independent": pa * pb, "lift": pab / (pa * pb) if pa * pb > 0 else np.nan})
    return pd.DataFrame(rows).set_index(["A", "B"])


# --- posterior draws ----------------------------------------------------------------------------

def level_paths(hist: np.ndarray, paths: np.ndarray, k: int = 1) -> np.ndarray:
    """Join history to forecast draws and take the ``k``-quarter trailing mean (k = 1 leaves them as they are).

    ``hist`` is the data up to the last observed quarter (at least ``k`` values) and ``paths`` the draws
    (rows = draws, columns = forecast quarters). Returns (draws, 1 + horizon): column 0 is the last
    observed quarter, column h the h-th forecast quarter.
    """
    hist = np.asarray(hist, dtype=float)[-k:]
    full = np.hstack([np.tile(hist, (paths.shape[0], 1)), paths])
    csum = np.cumsum(full, axis=1)
    csum = np.hstack([np.zeros((full.shape[0], 1)), csum])
    mean = (csum[:, k:] - csum[:, :-k]) / k
    return mean[:, -(paths.shape[1] + 1):]


def rise_draws(x: np.ndarray, thr: float, window: int = 4, starts=(0,)) -> np.ndarray:
    """Per-draw rise flags (draws x starts). A window starting at ``s`` compares columns s+1..s+window with column s."""
    out = [(x[:, s + 1:s + 1 + window].max(axis=1) - x[:, s]) >= thr for s in starts]
    return np.column_stack(out)


def sustained_draws(x: np.ndarray, level: float, n: int, starts=(0,)) -> np.ndarray:
    """Per-draw sustained-level flags (draws x starts): ``x`` at or above ``level`` in columns s+1..s+n."""
    return np.column_stack([(x[:, s + 1:s + 1 + n] >= level).all(axis=1) for s in starts])


def joint_table(flags: dict[str, np.ndarray]) -> pd.DataFrame:
    """Probability of each trigger and of every pair and larger combination, from per-draw boolean flags
    (one 1-D array per trigger, all the same length)."""
    names = list(flags)
    rows = {}
    for r in range(1, len(names) + 1):
        for combo in combinations(names, r):
            rows[" + ".join(combo)] = float(np.logical_and.reduce([flags[c] for c in combo]).mean())
    return pd.Series(rows, name="probability").to_frame()


# --- a simple model for Brent --------------------------------------------------------------------

def simulate_log_ar1(x: pd.Series, horizon: int, n_paths: int = 20000, seed: int = 1) -> tuple[np.ndarray, dict]:
    """Simulate ``x`` forward from its last value with an AR(1) fitted to log ``x`` by least squares and
    normal errors. Not the SBVAR: Brent is exogenous there, so this is the only forecast of it we have.
    Returns (n_paths x horizon) levels and the fitted parameters."""
    y = np.log(x.to_numpy(dtype=float))
    X = np.column_stack([np.ones(len(y) - 1), y[:-1]])
    (c, phi), *_ = np.linalg.lstsq(X, y[1:], rcond=None)
    resid = y[1:] - X @ np.array([c, phi])
    sigma = float(resid.std(ddof=2))
    rng = np.random.default_rng(seed)
    cur = np.full(n_paths, y[-1])
    out = np.empty((n_paths, horizon))
    for h in range(horizon):
        cur = c + phi * cur + sigma * rng.standard_normal(n_paths)
        out[:, h] = np.exp(cur)
    return out, {"const": float(c), "phi": float(phi), "sigma": sigma, "long_run_price": float(np.exp(c / (1 - phi)))}
