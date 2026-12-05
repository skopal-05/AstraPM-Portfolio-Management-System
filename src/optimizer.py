import numpy as np
from .config import ASSETS, ASSET_CAPS, RISK_AVERSION, RISK_EQUITY_CAP, BASE_MEAN

def project_box_simplex(v, lower, upper, total=1.0):
    v = np.asarray(v, dtype=float)
    lo = np.asarray(lower, dtype=float)
    hi = np.asarray(upper, dtype=float)
    if np.any(lo > hi) or lo.sum() > total + 1e-10 or hi.sum() < total - 1e-10:
        raise ValueError("infeasible allocation bounds")
    left, right = float(np.min(v-hi))-1.0, float(np.max(v-lo))+1.0
    for _ in range(36):
        mid = (left + right) / 2
        w = np.clip(v-mid, lo, hi)
        if w.sum() > total:
            left = mid
        else:
            right = mid
    w = np.clip(v-(left+right)/2, lo, hi)
    # Numerical residue is absorbed by assets with remaining headroom.
    residue = total - w.sum()
    for i in range(len(w)):
        if abs(residue) < 1e-11: break
        room = (hi[i]-w[i]) if residue > 0 else (w[i]-lo[i])
        delta = np.sign(residue) * min(abs(residue), room)
        w[i] += delta; residue -= delta
    return w

def optimize_weights(client, expected_monthly, covariance_monthly, previous):
    mu = np.asarray(expected_monthly, dtype=float) * 12.0
    cov = np.asarray(covariance_monthly, dtype=float) * 12.0
    prev = np.array([previous[a] for a in ASSETS], dtype=float)
    upper = np.array(ASSET_CAPS[client.risk_tier], dtype=float)
    for a in client.restricted_assets:
        if a in ASSETS: upper[ASSETS.index(a)] = 0.0
    lower = np.zeros(len(ASSETS)); lower[-1] = client.liquidity_reserve
    # Aggregate equity cap is enforced by reducing the two equity upper bounds proportionally.
    equity_cap = RISK_EQUITY_CAP[client.risk_tier]
    if upper[0] + upper[1] > equity_cap:
        scale = equity_cap / (upper[0] + upper[1])
        upper[0] *= scale; upper[1] *= scale
    # Ensure feasibility even when restricted assets and reserve constraints interact.
    if upper.sum() < 1.0:
        raise ValueError("client mandate leaves insufficient investable capacity")
    lam = RISK_AVERSION[client.risk_tier]
    w = prev.copy()
    step = 0.12
    for _ in range(45):
        grad = mu - 2.0*lam*(cov @ w) - 0.0015*np.sign(w-prev)
        nxt = project_box_simplex(w + step*grad, lower, upper)
        if np.max(np.abs(nxt-w)) < 1e-9:
            w = nxt; break
        w = nxt
    return {a: float(x) for a, x in zip(ASSETS, w)}
