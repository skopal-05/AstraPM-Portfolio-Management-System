from .config import ASSETS

SCENARIOS = {
    "Equity crash": {"india_equity":-.25,"global_equity":-.22,"gov_bonds":.025,"corp_bonds":-.04,"gold":.06,"cash":0.0},
    "Rate shock": {"india_equity":-.08,"global_equity":-.07,"gov_bonds":-.09,"corp_bonds":-.06,"gold":-.03,"cash":0.0},
    "Liquidity squeeze": {"india_equity":-.14,"global_equity":-.16,"gov_bonds":-.01,"corp_bonds":-.12,"gold":.02,"cash":0.0},
}

def run_stress(weights_by_client, values_by_client):
    rows = []
    for scenario, shocks in SCENARIOS.items():
        total_before = sum(values_by_client.values())
        loss = sum(values_by_client[c] * sum(weights_by_client[c][a]*shocks[a] for a in ASSETS)
                   for c in values_by_client)
        rows.append({"scenario":scenario,"portfolio_loss":loss,
                     "loss_pct":loss/total_before if total_before else 0.0,
                     "stressed_value":total_before+loss})
    return rows
