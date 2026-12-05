from src.engine import PortfolioSimulation

def test_full_50_client_24_month_simulation():
    result=PortfolioSimulation(50,24).run()
    s=result["summary"]
    assert s["clients"]==50 and s["months"]==24
    assert s["orders_evaluated"]==1200
    assert s["orders_executed"]+s["orders_rejected"]==1200
    assert s["executed_compliance_breaches"]==0
    assert len(result["clients"])==50
    assert len(result["monthly"])==24
    assert len(result["audit"])==1200
    assert len(result["stress"])==3
