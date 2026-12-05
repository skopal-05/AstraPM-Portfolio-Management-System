from src.engine import PortfolioSimulation
from src.market import generate_market

def test_market_data_changes_for_unseen_seed():
    a=generate_market(24,seed=27)
    b=generate_market(24,seed=912)
    assert not a.equals(b)
    assert a.shape==b.shape==(24,7)

def test_simulation_reproducible_for_same_seed():
    a=PortfolioSimulation(8,6,seed=77).run()["summary"]
    b=PortfolioSimulation(8,6,seed=77).run()["summary"]
    assert a["final_value"]==b["final_value"]
    assert a["orders_evaluated"]==b["orders_evaluated"]
