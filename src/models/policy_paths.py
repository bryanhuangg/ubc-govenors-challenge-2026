"""Draw-wise policy-path interventions, separate from the forecast estimator.

Uses the team's standardised, homoskedastic bsvars specification. The R
bridge exports joint parameter draws; all simulation stays here. Results
are conditional means under structural interventions, not a reweighted
conditional parameter posterior or a full predictive distribution.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
from typing import Mapping, Sequence

import numpy as np
import pandas as pd

from ._r import flags, rscript_path

R_SCRIPT = Path(__file__).with_name("policy_paths_draws.R")


@dataclass
class Draws:
    names: list[str]
    A: np.ndarray  # draw, variable, regressor; lag 1 first, constant last
    impact: np.ndarray  # draw, variable, structural shock
    mean: np.ndarray
    scale: np.ndarray
    state: np.ndarray  # draw, lagged variable
    lags: int
    versions: dict


def fit(data: pd.DataFrame, lags: int = 8, *, stationary: Sequence[str],
        draws: int = 5000, burn: int = 1000, seed: int = 1,
        cache: Path | None = None) -> Draws:
    """Estimate joint draws; optional exact-input cache belongs under reports/."""
    if not isinstance(data.index, pd.DatetimeIndex) or data.index.has_duplicates:
        raise ValueError("data needs a unique quarterly DatetimeIndex")
    if not data.index.equals(pd.date_range(data.index[0],periods=len(data),freq="QS")):
        raise ValueError("data must be sorted, gap-free quarter-start observations")
    if data.columns.has_duplicates or data.columns[-1] != "POLICY_RATE":
        raise ValueError("columns must be unique, with POLICY_RATE last")
    y = data.to_numpy(dtype=float)
    if not np.isfinite(y).all() or np.any(y.std(axis=0,ddof=1)==0):
        raise ValueError("data contains missing, nonfinite or constant columns")
    if min(lags,draws,burn)<1 or lags>=len(data):
        raise ValueError("lags, draws and burn must be positive; lags < sample size")
    stationary_flags = flags(data,stationary)
    config = dict(lags=lags,draws=draws,burn=burn,seed=seed,stationary=stationary_flags,
                  names=list(data.columns),bridge_sha256=hashlib.sha256(R_SCRIPT.read_bytes()).hexdigest())
    digest = hashlib.sha256(pd.util.hash_pandas_object(data,index=True).values.tobytes()+json.dumps(config,sort_keys=True).encode()).hexdigest()
    cached = None
    if cache is not None:
        cache = Path(cache); cache.mkdir(parents=True,exist_ok=True)
        cached = cache / f"draws_{digest}.npz"
    if cached is not None and cached.exists():
        with np.load(cached,allow_pickle=False) as f:
            A,impact = f["A"],f["impact"]
            versions = json.loads(str(f["versions"]))
    else:
        with tempfile.TemporaryDirectory(prefix="policy_draws_") as tmp:
            tmp = Path(tmp); data.to_csv(tmp/"panel.csv",index=False)
            cmd = [rscript_path(),str(R_SCRIPT),str(tmp/"panel.csv"),str(tmp),str(lags),str(draws),str(burn),str(seed),stationary_flags]
            proc = subprocess.run(cmd,capture_output=True,text=True)
            if proc.returncode:
                raise RuntimeError(f"policy draw estimation failed:\n{proc.stderr[-3000:]}")
            n = y.shape[1]
            A = np.loadtxt(tmp/"A.csv",delimiter=",").reshape(draws,n*lags+1,n).transpose(0,2,1)
            impact = np.loadtxt(tmp/"Binv.csv",delimiter=",").reshape(draws,n,n).transpose(0,2,1)
            versions = pd.read_csv(tmp/"versions.csv").iloc[0].to_dict()
        if cached is not None:
            np.savez_compressed(cached,A=A,impact=impact,versions=json.dumps(versions))
    mean,scale = y.mean(axis=0),y.std(axis=0,ddof=1)
    z = (y-mean)/scale
    state = np.broadcast_to(z[-lags:][::-1].reshape(-1),(draws,y.shape[1]*lags)).copy()
    if A.shape != (draws,y.shape[1],y.shape[1]*lags+1) or impact.shape != (draws,y.shape[1],y.shape[1]):
        raise ValueError("posterior dimensions do not match input")
    return Draws(list(data.columns),A,impact,mean,scale,state,lags,versions)


def condition_next(draws: Draws, observed: Mapping[str,float]) -> tuple[np.ndarray,np.ndarray]:
    """Gaussian conditional mean for the next quarter; unknowns remain nowcasts.

    Uses the estimated covariance per draw, leaving the parameter posterior
    unchanged. Does not sample residual uncertainty in unobserved variables.
    Returns next-quarter levels and shifted lag states, each by draw.
    """
    if not observed or set(observed)-set(draws.names):
        raise ValueError("observed must name a nonempty subset of model variables")
    ids = [draws.names.index(k) for k in observed]
    values = np.array(list(observed.values()),dtype=float)
    if not np.isfinite(values).all():
        raise ValueError("observed anchors must be finite")
    prediction = np.einsum("sij,sj->si",draws.A[:,:,:-1],draws.state)+draws.A[:,:,-1]
    sigma = draws.impact @ draws.impact.transpose(0,2,1)
    residual = (values-draws.mean[ids])/draws.scale[ids]-prediction[:,ids]
    weights = np.linalg.solve(sigma[:,ids][:,:,ids],residual[...,None])[...,0]
    state_now = prediction+np.einsum("sij,sj->si",sigma[:,:,ids],weights)
    levels = state_now*draws.scale+draws.mean
    np.testing.assert_allclose(levels[:,ids],np.broadcast_to(values,levels[:,ids].shape),rtol=0,atol=1e-9)
    return levels,np.concatenate([state_now,draws.state[:,:-len(draws.names)]],axis=1)


@dataclass
class Paths:
    levels: np.ndarray  # draw, path, horizon, variable
    shocks: np.ndarray  # draw, path, horizon; structural shock SD units
    labels: list[str]


def simulate(draws: Draws, targets: pd.DataFrame, *, state: np.ndarray | None = None,
             common_disturbance: np.ndarray | None = None) -> Paths:
    """Solve policy shocks for each draw and target path, shifting every lag.

    common_disturbance, if supplied, has shape (horizon, variable), in
    ORIGINAL data units. It is identical across policy alternatives and is
    an algebra diagnostic, not an identified tariff or oil shock.
    """
    t = targets.to_numpy(dtype=float)
    if not t.size or not np.isfinite(t).all() or targets.columns.has_duplicates:
        raise ValueError("targets need finite values and unique path names")
    H,K = t.shape; S,N = draws.A.shape[:2]
    initial = draws.state if state is None else np.asarray(state,dtype=float)
    if initial.shape != draws.state.shape or not np.isfinite(initial).all():
        raise ValueError("state must match posterior lag-state dimensions")
    if common_disturbance is not None:
        common_disturbance = np.asarray(common_disturbance,dtype=float)
        if common_disturbance.shape != (H,N) or not np.isfinite(common_disturbance).all():
            raise ValueError("common_disturbance must have shape (horizon, variable)")
    x = np.broadcast_to(initial[:,None,:],(S,K,N*draws.lags)).copy()
    policy = draws.impact[:,:,-1]
    if np.any(np.abs(policy[:,-1])<1e-12):
        raise ValueError("policy shock has zero rate impact")
    paths = np.empty((S,K,H,N)); shocks = np.empty((S,K,H))
    for h in range(H):
        v = np.einsum("sij,skj->ski",draws.A[:,:,:-1],x)+draws.A[:,:,-1][:,None,:]
        if common_disturbance is not None:
            v += common_disturbance[h]/draws.scale
        eps = ((t[h]-draws.mean[-1])/draws.scale[-1]-v[:,:,-1])/policy[:,-1,None]
        v += eps[:,:,None]*policy[:,None,:]
        paths[:,:,h,:] = v*draws.scale+draws.mean
        shocks[:,:,h] = eps
        x = np.concatenate([v,x[:,:,:-N]],axis=2)
    np.testing.assert_allclose(paths[:,:,:,-1],np.broadcast_to(t.T,(S,K,H)),rtol=0,atol=1e-9)
    return Paths(paths,shocks,list(targets.columns))


def summarize(values: np.ndarray, *, axis: int = 0) -> dict[str,np.ndarray]:
    """Parameter quantiles, not full predictive intervals."""
    return dict(zip(["q05","q16","median","q84","q95"],np.quantile(values,[.05,.16,.5,.84,.95],axis=axis)))


def differences(draws: Draws, paths: Paths, periods: Sequence[str], reference: str) -> pd.DataFrame:
    """Paired draw-wise differences from reference, in original data units."""
    j = paths.labels.index(reference); rows = []
    for k,label in enumerate(paths.labels):
        if k==j: continue
        delta = paths.levels[:,k]-paths.levels[:,j]
        summary = summarize(delta)
        for h,period in enumerate(periods):
            for i,name in enumerate(draws.names):
                rows.append(dict(comparison=label,variable=name,period=str(period),horizon=h+1,
                                 **{stat:float(v[h,i]) for stat,v in summary.items()}))
    return pd.DataFrame(rows)


def diagnostics(draws: Draws, paths: Paths, targets: pd.DataFrame) -> dict:
    """Root and target diagnostics. Shock size is NOT a modesty test."""
    S,N = draws.A.shape[:2]; p = draws.lags
    companion = np.zeros((S,N*p,N*p)); companion[:,:N,:] = draws.A[:,:,:-1]
    if p>1: companion[:,N:,:-N] = np.eye(N*(p-1))
    roots = np.abs(np.linalg.eigvals(companion)).max(axis=1)
    return dict(unstable_fraction=float(np.mean(roots>=1)),median_root=float(np.median(roots)),
                q95_root=float(np.quantile(roots,.95)),
                max_rate_target_error=float(np.max(np.abs(paths.levels[:,:,:,-1]-targets.to_numpy().T))),
                max_abs_individual_shock=float(np.max(np.abs(paths.shocks))),
                **draws.versions)


def convolution_error(draws: Draws, paths: Paths, count: int = 100) -> float:
    """Independent lag-polynomial IRF check of paired policy responses."""
    S,K,H,N = paths.levels.shape; error = 0.
    for s in range(min(count,S)):
        irf = np.zeros((H,N)); irf[0] = draws.impact[s,:,-1]
        for h in range(1,H):
            for lag in range(1,min(draws.lags,h)+1):
                irf[h] += draws.A[s,:,(lag-1)*N:lag*N] @ irf[h-lag]
        for k in range(1,K):
            for h in range(H):
                eps = paths.shocks[s,k,:h+1]-paths.shocks[s,0,:h+1]
                response = eps @ irf[:h+1][::-1]*draws.scale
                error = max(error,float(np.max(np.abs(response-(paths.levels[s,k,h]-paths.levels[s,0,h])))))
    return error
