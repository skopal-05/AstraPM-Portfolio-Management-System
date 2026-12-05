import numpy as np
import pandas as pd
from .config import ASSETS, BASE_MEAN, BASE_VOL, SEED

def generate_market(months=24, seed=SEED):
    rng = np.random.default_rng(seed)
    means = np.array(BASE_MEAN, dtype=float)
    vols = np.array(BASE_VOL, dtype=float)
    corr = np.array([
        [1,.72,-.12,.18,.12,0], [.72,1,-.08,.16,.10,0],
        [-.12,-.08,1,.62,.08,.08], [.18,.16,.62,1,.12,.04],
        [.12,.10,.08,.12,1,0], [0,0,.08,.04,0,1]
    ], dtype=float)
    cov = np.outer(vols, vols) * corr
    chol = np.linalg.cholesky(cov + np.eye(len(ASSETS))*1e-12)
    rows, regimes = [], []
    for m in range(1, months+1):
        regime = "stress" if m in (8, 17) else ("rally" if m in (5, 6, 14, 15, 22) else "base")
        mu = means.copy()
        if regime == "stress":
            mu += np.array([-.055, -.045, .009, -.006, .012, .0002])
        elif regime == "rally":
            mu += np.array([.018, .015, -.002, .001, -.004, 0])
        shock = rng.standard_normal(len(ASSETS)) @ chol.T
        ret = np.clip(mu + shock, -.30, .22)
        rows.append(ret); regimes.append(regime)
    frame = pd.DataFrame(rows, columns=ASSETS, index=range(1, months+1))
    frame["regime"] = regimes
    return frame
