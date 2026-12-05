from dataclasses import dataclass, field
from typing import Dict, List

@dataclass
class ClientProfile:
    client_id: str
    risk_tier: str
    horizon_years: int
    liquidity_reserve: float
    restricted_assets: List[str]
    initial_capital: float

@dataclass
class Order:
    order_id: str
    client_id: str
    month: int
    target_weights: Dict[str, float]
    rationale: str

@dataclass
class Execution:
    accepted: bool
    reason: str
    turnover: float = 0.0
    cost: float = 0.0
