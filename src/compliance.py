import numpy as np
from .config import ASSETS, ASSET_CAPS, RISK_EQUITY_CAP

class ComplianceGateway:
    """Independent, fail-closed pre-trade authorization boundary."""
    def validate(self, client, weights):
        reasons = []
        if set(weights) != set(ASSETS):
            return False, ["asset_universe_mismatch"]
        values = np.array([weights[a] for a in ASSETS], dtype=float)
        if not np.all(np.isfinite(values)): reasons.append("non_finite_weight")
        if np.any(values < -1e-9): reasons.append("negative_weight")
        if abs(float(np.sum(values))-1.0) > 1e-6: reasons.append("weights_do_not_sum_to_one")
        if weights.get("cash", -1) + 1e-9 < client.liquidity_reserve: reasons.append("liquidity_reserve_breach")
        for a in client.restricted_assets:
            if weights.get(a, 0) > 1e-9: reasons.append(f"restricted_asset:{a}")
        caps = ASSET_CAPS[client.risk_tier]
        for a, cap in zip(ASSETS, caps):
            if weights[a] > cap + 1e-6: reasons.append(f"asset_concentration:{a}")
        equity = weights["india_equity"] + weights["global_equity"]
        if equity > RISK_EQUITY_CAP[client.risk_tier] + 1e-6: reasons.append("equity_exposure_limit")
        return len(reasons) == 0, reasons
