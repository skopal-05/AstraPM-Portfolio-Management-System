import math
from concurrent.futures import ThreadPoolExecutor
from src.engine import create_clients, initial_weights
from src.execution import ExecutionGateway
from src.models import Order
from src.config import ASSETS

def test_nan_and_infinity_rejected():
    client=create_clients(3)[1]
    current=initial_weights(client)
    for bad in (float("nan"), float("inf")):
        target=current.copy()
        target["cash"]=bad
        order=Order(f"bad-{str(bad)}",client.client_id,1,target,"adversarial")
        result=ExecutionGateway().execute(order,client,current)
        assert not result.accepted

def test_risk_and_suitability_gates_are_mandatory():
    client=create_clients(3)[1]
    current=initial_weights(client)
    gateway=ExecutionGateway()
    order=Order("risk-denied",client.client_id,1,current,"test")
    assert gateway.execute(order,client,current,risk_approved=False).reason=="risk_gate_rejected"
    order2=Order("suitability-denied",client.client_id,1,current,"test")
    assert gateway.execute(order2,client,current,suitable=False).reason=="suitability_gate_rejected"

def test_concurrent_duplicate_requests_only_one_accepts():
    client=create_clients(3)[1]
    current=initial_weights(client)
    order=Order("concurrent-duplicate",client.client_id,1,current,"concurrency")
    gateway=ExecutionGateway()
    def submit(_):
        return gateway.execute(order,client,current).accepted
    with ThreadPoolExecutor(max_workers=12) as pool:
        outcomes=list(pool.map(submit,range(40)))
    assert sum(outcomes)==1

def test_client_restrictions_are_isolated():
    clients=create_clients(4)
    gateway=ExecutionGateway()
    outcomes=[]
    for c in clients:
        w=initial_weights(c)
        order=Order("isolated-"+c.client_id,c.client_id,1,w,"isolation")
        outcomes.append(gateway.execute(order,c,w).accepted)
    assert all(outcomes)
