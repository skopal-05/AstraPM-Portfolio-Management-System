from src.engine import create_clients, initial_weights
from src.compliance import ComplianceGateway
from src.config import ASSETS

def test_valid_mandate_passes():
    c=create_clients(3)[1]
    ok,reasons=ComplianceGateway().validate(c,initial_weights(c))
    assert ok, reasons

def test_restricted_asset_fails_closed():
    c=create_clients(1)[0]
    w=initial_weights(c)
    restricted=c.restricted_assets[0]
    w[restricted]=.05
    w["cash"]-=.05
    ok,reasons=ComplianceGateway().validate(c,w)
    assert not ok
    assert any("restricted_asset" in x for x in reasons)

def test_bad_weight_sum_rejected():
    c=create_clients(3)[1]
    w=initial_weights(c); w["cash"]+=.2
    ok,reasons=ComplianceGateway().validate(c,w)
    assert not ok and "weights_do_not_sum_to_one" in reasons
