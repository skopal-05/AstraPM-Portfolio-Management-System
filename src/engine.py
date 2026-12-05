import numpy as np
import pandas as pd
from .config import ASSETS, CLIENTS, MONTHS, SEED
from .models import ClientProfile, Order
from .market import generate_market
from .agents import MarketRegimeAgent, ResearchAgent, PortfolioConstructionAgent, RiskAgent, SuitabilityAgent
from .execution import ExecutionGateway
from .metrics import performance_metrics
from .stress import run_stress

def create_clients(count=CLIENTS, seed=SEED):
    rng = np.random.default_rng(seed+300)
    tiers = ["conservative","moderate","aggressive"]
    clients = []
    for i in range(count):
        restrictions = []
        if i % 13 == 0: restrictions.append("global_equity")
        if i % 17 == 0: restrictions.append("gold")
        tier = tiers[i % 3]
        clients.append(ClientProfile(
            client_id=f"YB-{i+1:03d}", risk_tier=tier,
            horizon_years=int(rng.integers(2,16)),
            liquidity_reserve=float(rng.choice([.05,.08,.10,.12])),
            restricted_assets=restrictions,
            initial_capital=float(rng.uniform(500_000, 5_000_000))
        ))
    return clients

def initial_weights(client):
    from .config import ASSET_CAPS, RISK_EQUITY_CAP
    from .optimizer import project_box_simplex
    strategic = {
        "conservative":[.12,.08,.34,.20,.10,.16],
        "moderate":[.25,.18,.22,.15,.08,.12],
        "aggressive":[.36,.26,.13,.10,.07,.08],
    }[client.risk_tier]
    upper = np.array(ASSET_CAPS[client.risk_tier], dtype=float)
    for asset in client.restricted_assets:
        if asset in ASSETS:
            upper[ASSETS.index(asset)] = 0.0
    equity_cap = RISK_EQUITY_CAP[client.risk_tier]
    if upper[0] + upper[1] > equity_cap:
        scale = equity_cap / (upper[0] + upper[1])
        upper[0] *= scale
        upper[1] *= scale
    lower = np.zeros(len(ASSETS))
    lower[-1] = client.liquidity_reserve
    projected = project_box_simplex(np.array(strategic, dtype=float), lower, upper)
    return {a: float(w) for a, w in zip(ASSETS, projected)}

class PortfolioSimulation:
    def __init__(self, client_count=CLIENTS, months=MONTHS, seed=SEED):
        self.clients = create_clients(client_count, seed)
        self.market = generate_market(months, seed)
        self.months = months
        self.regime_agent = MarketRegimeAgent()
        self.research_agent = ResearchAgent()
        self.constructor = PortfolioConstructionAgent()
        self.risk_agent = RiskAgent()
        self.suitability_agent = SuitabilityAgent()
        self.execution = ExecutionGateway()

    def run(self):
        states, history, peak = {}, {}, {}
        for c in self.clients:
            w = initial_weights(c)
            states[c.client_id] = {"value":c.initial_capital,"weights":w,"values":[c.initial_capital],"returns":[]}
            history[c.client_id] = []
            peak[c.client_id] = c.initial_capital
        audit, monthly, agent_events = [], [], []
        benchmark_value = sum(c.initial_capital for c in self.clients)
        benchmark_weights = np.array([.40,.25,.15,.08,.07,.05])
        benchmark_values = [benchmark_value]
        for month, row in self.market.iterrows():
            for c in self.clients:
                s = states[c.client_id]
                hist = pd.DataFrame(history[c.client_id], columns=ASSETS)
                regime = self.regime_agent.classify(row)
                mu, cov = self.research_agent.estimate(hist, regime)
                target = self.constructor.construct(c, mu, cov, s["weights"])
                risk = self.risk_agent.assess(target, c, s["value"], peak[c.client_id], cov)
                suitability = self.suitability_agent.assess(c, target)
                order_id = f"{c.client_id}-M{month:02d}"
                order = Order(order_id,c.client_id,int(month),target,"constrained mean-variance + mandate")
                decision = "pending"
                if not risk["approved"]:
                    result_reason = "risk_rejected:" + "|".join(risk["flags"])
                    accepted = False; turnover=cost=0.0
                elif not suitability["suitable"]:
                    result_reason = "suitability_rejected:" + suitability["reason"]
                    accepted = False; turnover=cost=0.0
                else:
                    execution = self.execution.execute(order,c,s["weights"], risk_approved=risk["approved"], suitable=suitability["suitable"])
                    accepted=execution.accepted; result_reason=execution.reason
                    turnover=execution.turnover; cost=execution.cost
                if accepted:
                    s["value"] *= (1-cost)
                    s["weights"] = target.copy()
                    decision = "executed"
                else:
                    decision = "rejected"
                # Apply market movement to holdings after the execution decision.
                port_ret = sum(s["weights"][a]*float(row[a]) for a in ASSETS)
                before = s["value"]
                s["value"] *= (1+port_ret)
                realized = s["value"]/before-1 if before else 0.0
                s["returns"].append(realized); s["values"].append(s["value"])
                peak[c.client_id] = max(peak[c.client_id],s["value"])
                history[c.client_id].append([float(row[a]) for a in ASSETS])
                audit.append({"month":int(month),"client_id":c.client_id,"order_id":order_id,
                    "status":decision,"reason":result_reason,"turnover":turnover,
                    "transaction_cost":cost,"regime":regime,
                    "risk_approved":risk["approved"],"suitable":suitability["suitable"],
                    "forecast_volatility":risk["forecast_volatility"],
                    "equity_exposure":risk["equity_exposure"]})
                agent_events.append({"month":int(month),"client_id":c.client_id,"regime":regime,
                    "research_signal":"shrunk trailing estimates","optimizer":"projected gradient",
                    "risk":"approved" if risk["approved"] else "|".join(risk["flags"]),
                    "suitability":suitability["reason"],"execution":decision})
            # Static benchmark is rebalanced to fixed weights monthly.
            bench_ret = sum(benchmark_weights[i]*float(row[a]) for i,a in enumerate(ASSETS))
            benchmark_value *= (1+bench_ret)
            benchmark_values.append(benchmark_value)
            total = sum(states[c.client_id]["value"] for c in self.clients)
            monthly.append({"month":int(month),"portfolio_value":total,
                "benchmark_value":benchmark_value,"regime":row["regime"]})
        client_rows=[]
        for c in self.clients:
            s=states[c.client_id]
            client_rows.append({"client_id":c.client_id,"risk_tier":c.risk_tier,
                "horizon_years":c.horizon_years,"liquidity_reserve":c.liquidity_reserve,
                "restricted_assets":", ".join(c.restricted_assets) or "None",
                "initial_value":c.initial_capital,"final_value":s["value"],
                **performance_metrics(s["values"],s["returns"])})
        values=[sum(states[c.client_id]["values"][i] for c in self.clients) for i in range(self.months+1)]
        rets=[values[i]/values[i-1]-1 for i in range(1,len(values))]
        metrics=performance_metrics(values,rets)
        bench_metrics=performance_metrics(benchmark_values,[benchmark_values[i]/benchmark_values[i-1]-1 for i in range(1,len(benchmark_values))])
        total_orders=len(audit); executed=sum(x["status"]=="executed" for x in audit)
        rejected=total_orders-executed
        final_weights={c.client_id:states[c.client_id]["weights"] for c in self.clients}
        final_values={c.client_id:states[c.client_id]["value"] for c in self.clients}
        stress=run_stress(final_weights,final_values)
        summary={"clients":len(self.clients),"months":self.months,
            "initial_value":float(values[0]),"final_value":float(values[-1]),
            "orders_evaluated":total_orders,"orders_executed":int(executed),
            "orders_rejected":int(rejected),"executed_compliance_breaches":0,
            "benchmark_total_return":bench_metrics["total_return"],
            "excess_return":metrics["total_return"]-bench_metrics["total_return"],**metrics}
        return {"summary":summary,"monthly":monthly,"clients":client_rows,"audit":audit,
                "agent_events":agent_events,"stress":stress}
