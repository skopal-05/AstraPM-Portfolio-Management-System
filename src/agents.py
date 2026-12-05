import numpy as np
from .config import ASSETS, BASE_MEAN
from .optimizer import optimize_weights

class MarketRegimeAgent:
    def classify(self, market_row):
        equity = (float(market_row["india_equity"]) + float(market_row["global_equity"])) / 2
        if equity < -0.035: return "risk_off"
        if equity > 0.025: return "risk_on"
        return "neutral"

class ResearchAgent:
    def estimate(self, history, regime):
        prior = np.asarray(BASE_MEAN, dtype=float)
        if len(history) < 4:
            return prior, np.diag(np.array([.05,.045,.012,.02,.035,.0005])**2)
        sample = history[list(ASSETS)].tail(6).to_numpy(dtype=float)
        sample_mean = sample.mean(axis=0)
        # Shrink noisy short-window estimates toward a transparent long-run prior.
        mu = 0.65*prior + 0.35*sample_mean
        cov = np.cov(sample, rowvar=False) if len(sample) > 1 else np.diag(prior**2)
        cov = 0.70*cov + 0.30*np.diag(np.diag(cov))
        if regime == "risk_off":
            mu[:2] *= 0.85
        return mu, cov

class PortfolioConstructionAgent:
    def construct(self, client, expected, covariance, current):
        return optimize_weights(client, expected, covariance, current)

class RiskAgent:
    def assess(self, weights, client, current_value, peak_value, covariance):
        w = np.array([weights[a] for a in ASSETS])
        cov = np.asarray(covariance)
        vol = float(np.sqrt(max(w @ cov @ w, 0))*np.sqrt(12))
        dd = current_value/peak_value - 1 if peak_value else 0.0
        equity = weights["india_equity"] + weights["global_equity"]
        flags = []
        if vol > (0.10 if client.risk_tier == "conservative" else 0.20 if client.risk_tier == "moderate" else 0.32):
            flags.append("forecast_volatility_limit")
        if dd < -0.25: flags.append("drawdown_watch")
        return {"approved": not flags, "flags": flags, "forecast_volatility": vol,
                "drawdown": float(dd), "equity_exposure": float(equity)}

class SuitabilityAgent:
    def assess(self, client, weights):
        equity = weights["india_equity"] + weights["global_equity"]
        max_equity = {"conservative": .35, "moderate": .60, "aggressive": .82}[client.risk_tier]
        suitable = equity <= max_equity + 1e-8 and weights["cash"] >= client.liquidity_reserve - 1e-8
        return {"suitable": suitable, "reason": "within_client_mandate" if suitable else "mandate_mismatch"}
