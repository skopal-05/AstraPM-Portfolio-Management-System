ASSETS = ("india_equity", "global_equity", "gov_bonds", "corp_bonds", "gold", "cash")
ASSET_LABELS = {
    "india_equity": "India Equity", "global_equity": "Global Equity",
    "gov_bonds": "Government Bonds", "corp_bonds": "Corporate Bonds",
    "gold": "Gold", "cash": "Cash"
}
SEED = 27
CLIENTS = 50
MONTHS = 24
RISK_EQUITY_CAP = {"conservative": 0.35, "moderate": 0.60, "aggressive": 0.82}
RISK_AVERSION = {"conservative": 7.0, "moderate": 3.8, "aggressive": 2.0}
ASSET_CAPS = {
    "conservative": [0.22, 0.15, 0.45, 0.30, 0.18, 1.0],
    "moderate": [0.42, 0.30, 0.40, 0.30, 0.18, 1.0],
    "aggressive": [0.55, 0.40, 0.25, 0.20, 0.15, 1.0],
}
BASE_MEAN = [0.0080, 0.0070, 0.0032, 0.0040, 0.0042, 0.0010]
BASE_VOL = [0.050, 0.045, 0.012, 0.020, 0.035, 0.0005]
TRANSACTION_COST_BPS = 9.0
