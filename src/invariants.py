from math import isfinite
from .config import ASSETS

def validate_allocation(weights, tolerance=1e-6):
    if not isinstance(weights, dict) or set(weights) != set(ASSETS):
        return False, "asset_universe_mismatch"
    vals = list(weights.values())
    if not all(isinstance(x, (int, float)) and isfinite(float(x)) for x in vals):
        return False, "non_finite_or_non_numeric_weight"
    if any(float(x) < -tolerance for x in vals):
        return False, "negative_weight"
    if abs(sum(float(x) for x in vals) - 1.0) > tolerance:
        return False, "weights_do_not_sum_to_one"
    return True, "valid"
