from src.engine import create_clients, initial_weights
from src.execution import ExecutionGateway
from src.models import Order

def test_duplicate_order_is_idempotently_rejected():
    c=create_clients(3)[1]; current=initial_weights(c)
    order=Order("unique-1",c.client_id,1,current,"test")
    gateway=ExecutionGateway()
    first=gateway.execute(order,c,current)
    second=gateway.execute(order,c,current)
    assert first.accepted
    assert not second.accepted and second.reason=="duplicate_order_id"

def test_rejected_order_does_not_change_holdings():
    c=create_clients(1)[0]; current=initial_weights(c)
    target=current.copy(); target[c.restricted_assets[0]]=.10; target["cash"]-=.10
    order=Order("bad-1",c.client_id,1,target,"restricted asset test")
    gateway=ExecutionGateway()
    before=current.copy()
    result=gateway.execute(order,c,current)
    assert not result.accepted
    assert current==before
