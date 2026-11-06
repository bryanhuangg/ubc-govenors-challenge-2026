"""Beaudry, Carter and Lahiri, "The Central Bank's Dilemma" (IMF WP/26/97; NBER w31741): the model, solved.

Notation (all in percentage points, one model period = one year):
    pi_t  inflation gap (inflation minus 2% target)
    N_t   employment gap
    x_t   overheating  = pi_t + lam * N_t
    phi_t policy stance: the Bank commits to N_t = -phi_t * pi_t before seeing this year's supply shock
    th_t  supply shock (productivity surprise; an oil-price rise is a negative th), iid N(0, sig^2)

Phillips curve (wages set before the shock, prices after):   pi_t = lam*E[N_t] + E[pi_t] - th_t
Level-k expectations, level 0 = last year's outcome:          E^k[x_t] = (1 - lam*phi_t)^k * x_{t-1}
                                                               E^k[pi_t] = (1 - lam*phi_t)^(k-1) * x_{t-1}
Outcomes:  pi_t = (1-ph)^k x_{t-1} - th_t,   N_t = -phi_t pi_t,   x_t = (1-ph) pi_t,   with ph = lam*phi (effective stance)
Bank's per-period loss:  E[pi^2 + mu N^2] = (1 + mut*ph^2) * ((1-ph)^(2k) x_{t-1}^2 + sig^2),   mut = mu/lam^2

Run: python lkt_model.py   (writes out/model_*.json used by the explainer page)
"""
import json
from pathlib import Path

import numpy as np

OUT = Path(__file__).parent / "out"

# ---------------- baseline calibration (paper, Section 4.2) ----------------
BETA = 0.995      # Bank's discount factor (real neutral rate ~0.5%)
MU = 1.0          # equal weight on inflation and employment gaps
LAM = 0.092       # Phillips-curve slope (Bank of Canada estimates)
K = 2             # levels of thinking
SIG = 0.96        # std of the supply shock: std of annual (Dec/Dec) Canadian CPI inflation, 1996-2021.
                  # The policy function depends only on x/SIG, so this pins the pivot threshold (paper: ~4%).


def loss(ph, x, k=K, mut=MU / LAM**2, sig=SIG):
    """Expected one-period loss for effective stance ph, past overheating x."""
    return (1 + mut * ph**2) * ((1 - ph) ** (2 * k) * x**2 + sig**2)


def loss_parts(ph, x, k=K, mut=MU / LAM**2, sig=SIG):
    """The paper's decomposition (eq. 3.18) into four terms."""
    a = (1 - ph) ** (2 * k) * x**2
    return {"infl_from_expectations": a, "infl_from_shocks": sig**2 + 0 * ph,
            "slack_vs_expectations": mut * ph**2 * a, "slack_vs_shocks": mut * ph**2 * sig**2}


# ---------------- myopic Bank (beta = 0): closed-form-ish ----------------
def myopic_policy(xgrid, k=K, mut=MU / LAM**2, sig=SIG, ph=np.linspace(0, 1, 4001)):
    L = loss(ph[None, :], xgrid[:, None], k, mut, sig)
    return ph[L.argmin(axis=1)]


# ---------------- forward-looking Bank: value function iteration ----------------
def solve_vfi(k=K, mut=MU / LAM**2, sig=SIG, beta=BETA, xmax=14.0, nx=561, nph=801, nq=15, tol=1e-7, maxit=20000):
    xg = np.linspace(0, xmax, nx)                  # V is symmetric in x (loss uses x^2, shock symmetric)
    ph = np.linspace(0, 1, nph)
    z, w = np.polynomial.hermite_e.hermegauss(nq)  # E over th ~ N(0, sig^2)
    w = w / w.sum()
    th = sig * z
    flow = loss(ph[None, :], xg[:, None], k, mut, sig)                                     # (nx, nph)
    xnext = np.abs((1 - ph)[None, :, None] * ((1 - ph)[None, :, None] ** k * xg[:, None, None] - th[None, None, :]))
    xnext = np.minimum(xnext, xmax)                                                          # (nx, nph, nq)
    # precompute linear-interpolation weights
    pos = xnext / xmax * (nx - 1)
    i0 = np.clip(np.floor(pos).astype(int), 0, nx - 2)
    f = pos - i0
    V = flow.min(axis=1) / (1 - beta)
    for it in range(maxit):
        EV = ((V[i0] * (1 - f) + V[i0 + 1] * f) * w).sum(axis=2)
        Q = flow + beta * EV
        a = Q.argmin(axis=1)
        Vn = Q[np.arange(nx), a]
        # Howard improvement: iterate on the current policy a few times (fast with beta near 1)
        for _ in range(50):
            EVp = ((Vn[i0[np.arange(nx), a]] * (1 - f[np.arange(nx), a]) + Vn[i0[np.arange(nx), a] + 1] * f[np.arange(nx), a]) * w).sum(axis=1)
            Vn = flow[np.arange(nx), a] + beta * EVp
        if np.max(np.abs(Vn - V)) < tol * (1 + np.max(np.abs(V))):
            V = Vn
            break
        V = Vn
    EV = ((V[i0] * (1 - f) + V[i0 + 1] * f) * w).sum(axis=2)
    Q = flow + beta * EV
    a = Q.argmin(axis=1)
    return {"x": xg, "ph": ph[a], "V": V, "Q": Q, "phgrid": ph, "iters": it + 1}


def threshold(xg, phs):
    """Location of the largest jump in the policy function."""
    d = np.diff(phs)
    i = int(np.argmax(d))
    return float((xg[i] + xg[i + 1]) / 2), float(phs[i]), float(phs[i + 1])


def policy_at(sol, x):
    return float(np.interp(abs(x), sol["x"], sol["ph"]))


def simulate(sol, shocks, x0=0.0, rule=None, k=K, lam=LAM):
    """Simulate given a shock path. rule(t, x_prev, ph_opt) can override the optimal stance (policy-error scenarios)."""
    x = x0
    rows = []
    for t, th in enumerate(shocks):
        ph_opt = policy_at(sol, x)
        ph = ph_opt if rule is None else rule(t, x, ph_opt)
        e_pi = (1 - ph) ** (k - 1) * x            # wage-setters' expected inflation gap (level k)
        e_x = (1 - ph) ** k * x                   # their expected overheating = wage growth gap
        pi = e_x - th
        N = -(ph / lam) * pi
        xn = (1 - ph) * pi
        rows.append({"t": t, "x_prev": x, "ph": ph, "phi": ph / lam, "exp_pi": e_pi, "wage_gap": e_x,
                     "pi": pi, "N": N, "x": xn, "shock": th})
        x = xn
    return rows


def main():
    OUT.mkdir(exist_ok=True)
    res = {"calibration": {"beta": BETA, "mu": MU, "lam": LAM, "k": K, "sig": SIG, "mut": MU / LAM**2}}

    # 1) W-shaped loss: the paper's Figure 1 parameters (mu=10, k=1, x^2/sig^2 = 7.5, unit-slope Phillips curve)
    ph = np.linspace(0, 1, 201)
    x_fig1 = np.sqrt(7.5)
    parts = loss_parts(ph, x_fig1, k=1, mut=10, sig=1.0)
    total = sum(parts.values())
    no_cross = total - parts["slack_vs_expectations"]
    res["fig1"] = {"ph": ph.tolist(), **{k_: v.tolist() for k_, v in parts.items()},
                   "total": total.tolist(), "total_no_cross": no_cross.tolist()}
    # loss curves at several x for the baseline (myopic) to show the second valley appearing
    res["loss_by_x"] = {"ph": ph.tolist(), "curves": {str(xx): (loss(ph, xx, sig=1.0, mut=10, k=1) /
                                                               loss(ph, xx, sig=1.0, mut=10, k=1).min()).tolist()
                                                      for xx in [1.0, 2.0, 2.6, 3.2, 4.0]}}

    # 2) myopic optimal stance (paper Fig 4 analogue, mu=10, k=1, sig=1) and baseline myopic
    xg = np.linspace(0, 6, 601)
    res["myopic_fig4"] = {"x": xg.tolist(), "ph": myopic_policy(xg, k=1, mut=10, sig=1.0).tolist()}

    # 3) dynamic baseline + sensitivity in k and sig
    base = solve_vfi()
    thr = threshold(base["x"], base["ph"])
    xg2 = np.linspace(0, 14, 561)
    myo = myopic_policy(xg2)
    res["baseline"] = {"x": base["x"].tolist(), "ph": base["ph"].tolist(), "myopic_ph": myo.tolist(),
                       "threshold": thr, "myopic_threshold": threshold(xg2, myo), "iters": base["iters"]}
    sens = {}
    for kk in [1, 2, 3, 5, 40]:
        s = solve_vfi(k=kk)
        sens[f"k={kk}"] = {"ph": s["ph"].tolist(), "threshold": threshold(s["x"], s["ph"])}
    res["sens_k"] = sens
    sens_s = {}
    for ss in [0.71, 0.96, 1.18]:
        s = solve_vfi(sig=ss)
        sens_s[f"sig={ss}"] = {"ph": s["ph"].tolist(), "threshold": threshold(s["x"], s["ph"])}
    res["sens_sig"] = sens_s
    sens_m = {}
    for mm in [0.25, 0.5, 1.0, 2.0]:
        s = solve_vfi(mut=mm / LAM**2)
        sens_m[f"mu={mm}"] = {"ph": s["ph"].tolist(), "threshold": threshold(s["x"], s["ph"])}
    res["sens_mu"] = sens_m

    # 4) Section 5 experiment: start modestly overheated, one big adverse supply shock, then quiet.
    #    optimal vs 'too late' (stay on the low branch 3 periods) vs 'too gradual' (ramp over 3 periods to same peak)
    x_thr = thr[0]
    shocks = [0.0, -(x_thr + 1.0)] + [0.0] * 8          # big oil-type shock in year 1 (negative productivity)
    x0 = 1.0
    opt = simulate(base, shocks, x0=x0)
    pivot_t = next((r["t"] for r in opt if r["ph"] > thr[1] + 0.05), None)
    lowbranch = lambda x: float(np.interp(abs(x), base["x"][base["x"] < x_thr], base["ph"][base["x"] < x_thr]))
    peak = max(r["ph"] for r in opt)

    Qx = base["x"]; Q = base["Q"]; phg = base["phgrid"]

    def upper(x):   # the upper local optimum (the 'pivot' stance) at overheating x
        i = int(np.argmin(np.abs(Qx - abs(x)))); m = phg >= 0.3
        return float(phg[m][np.argmin(Q[i, m])])

    LAG = 3

    def too_late(t, x, ph_opt):
        # stay on the low branch for LAG years after the optimal pivot date, then jump to the upper local optimum
        if pivot_t is None or t < pivot_t:
            return ph_opt
        if t < pivot_t + LAG:
            return lowbranch(x)
        if t == pivot_t + LAG:
            return upper(x)
        return ph_opt

    late = simulate(base, shocks, x0=x0, rule=too_late)
    late_peak = late[pivot_t + LAG]["ph"]

    def gradual(t, x, ph_opt):
        # ramp up evenly over LAG years to the same peak stance, then revert to the optimal policy
        if pivot_t is None or t < pivot_t:
            return ph_opt
        if t < pivot_t + LAG:
            lo = lowbranch(x)
            return lo + (late_peak - lo) * (t - pivot_t + 1) / LAG
        return ph_opt

    grad = simulate(base, shocks, x0=x0, rule=gradual)
    res["scenarios"] = {"shocks": shocks, "x0": x0, "pivot_t": pivot_t, "optimal": opt, "too_late": late, "too_gradual": grad,
                        "cum_loss": {n: float(sum(BETA**r["t"] * (r["pi"]**2 + MU * r["N"]**2) for r in s))
                                     for n, s in [("optimal", opt), ("too_late", late), ("too_gradual", grad)]}}

    # 5) Model-implied version of the empirical test: simulate a long history with optimal policy,
    #    regress wage-setters' expected inflation on lagged overheating (eq. 7.36), and look at the residual
    rng = np.random.default_rng(7)
    T, every = 4000, 40
    sh = rng.normal(0, SIG, T)
    episode = [-1.6, -2.0, -2.6, 0.0, 0.0, 0.0, 0.0, 0.0]   # a run of adverse supply shocks (oil, tariffs, ...)
    for start in range(every, T - len(episode), every):      # roughly one such episode a generation
        sh[start:start + len(episode)] = episode
    sh = np.concatenate([sh, [0.0, 0.0, 0.0], episode, [0.0] * 4])
    sim = simulate(base, sh, x0=0.0)
    e = np.array([r["exp_pi"] for r in sim]); xl = np.array([r["x_prev"] for r in sim])
    A = np.column_stack([np.ones_like(xl), xl])
    b = np.linalg.lstsq(A[:T], e[:T], rcond=None)[0]
    resid = e - A @ b
    n_tail = 3 + len(episode) + 4
    tail = sim[-n_tail:]
    phbar = float(np.mean([r["ph"] for r in sim[:T]]))
    res["model_test"] = {"coef": b.tolist(), "phbar": phbar, "share_pivot_years": float(np.mean([r["ph"] > 0.3 for r in sim[:T]])),
                         "tail": [{**r, "resid": float(resid[len(sim) - n_tail + i]),
                                   "resid_theory": float(((1 - r["ph"]) - (1 - phbar)) * r["x_prev"])} for i, r in enumerate(tail)]}

    # 6) where is Canada today on the policy function? pi gap from 2026 CPI (Jan-Sep avg ~2.6-3.1), N gap from slack
    canada = {}
    for label, pi_gap, n_gap in [("headline Sept 2026 (3.1%), slack -0.75%", 1.1, -0.75),
                                 ("Jan-Sep 2026 avg CPI (~2.6%), slack -0.75%", 0.6, -0.75),
                                 ("headline 3.1%, Bank's slack -1.3%", 1.1, -1.3)]:
        xx = pi_gap + LAM * n_gap
        canada[label] = {"x": xx, "ph": policy_at(base, xx), "distance_to_threshold": x_thr - xx}
    res["canada_now"] = canada
    json.dump(res, open(OUT / "model.json", "w"))

    print("VFI iterations", base["iters"])
    print("baseline threshold (x, ph_low, ph_high):", [round(v, 3) for v in thr], " -> phi jumps", round(thr[1] / LAM, 2), "to", round(thr[2] / LAM, 2))
    print("myopic threshold:", [round(v, 3) for v in res["baseline"]["myopic_threshold"]])
    for n, s in sens.items(): print(n, [round(v, 3) for v in s["threshold"]])
    for n, s in sens_s.items(): print(n, [round(v, 3) for v in s["threshold"]])
    for n, s in sens_m.items(): print(n, [round(v, 3) for v in s["threshold"]])
    print("pivot_t", pivot_t, "cum losses", {k_: round(v, 1) for k_, v in res["scenarios"]["cum_loss"].items()})
    for n in ["optimal", "too_late", "too_gradual"]:
        print(n, [(r["t"], round(r["ph"], 2), round(r["pi"], 2), round(r["N"], 2), round(r["exp_pi"], 2)) for r in res["scenarios"][n][:7]])
    print("model test coef", [round(v, 3) for v in b], "phbar", round(res["model_test"]["phbar"], 3))
    for r in res["model_test"]["tail"]:
        print(round(r["shock"], 2), round(r["x_prev"], 2), round(r["ph"], 3), round(r["exp_pi"], 2), round(r["resid"], 3), round(r["resid_theory"], 3))
    print(json.dumps(canada, indent=1))


if __name__ == "__main__":
    main()
