from threading import Lock
from .compliance import ComplianceGateway
from .config import ASSETS, TRANSACTION_COST_BPS
from .models import Execution

class ExecutionGateway:
    """Independent fail-closed authorization + thread-safe idempotent execution gate.

    The gateway serializes authorization/registration of order IDs. It does not mutate
    portfolio holdings; the simulation engine applies accepted executions to account state.
    """
    def __init__(self):
        self.compliance = ComplianceGateway()
        self.processed = set()
        self._lock = Lock()

    def execute(self, order, client, current, *, risk_approved=True, suitable=True):
        with self._lock:
            if order.order_id in self.processed:
                return Execution(False, "duplicate_order_id")
            if not risk_approved:
                return Execution(False, "risk_gate_rejected")
            if not suitable:
                return Execution(False, "suitability_gate_rejected")
            if not isinstance(order.target_weights, dict):
                return Execution(False, "invalid_order_payload")
            ok, reasons = self.compliance.validate(client, order.target_weights)
            if not ok:
                return Execution(False, "compliance_rejected:" + "|".join(reasons))
            if set(current) != set(ASSETS):
                return Execution(False, "invalid_current_portfolio")
            turnover = sum(abs(order.target_weights[a]-current[a]) for a in ASSETS)/2
            cost = turnover * TRANSACTION_COST_BPS / 10000
            self.processed.add(order.order_id)
            return Execution(True, "accepted", turnover, cost)
