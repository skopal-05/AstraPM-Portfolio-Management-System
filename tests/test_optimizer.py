import numpy as np
from src.engine import create_clients, initial_weights
from src.optimizer import project_box_simplex, optimize_weights
from src.config import ASSETS

def test_projection_is_box_simplex():
    w=project_box_simplex([.9,.8,.7,.6],[0,0,0,.1],[.4,.4,.4,1])
    assert abs(w.sum()-1)<1e-8
    assert np.all(w>=-1e-9) and np.all(w<=[.4,.4,.4,1]+np.array([1e-8]*4))

def test_optimizer_respects_mandate():
    c=create_clients(1)[0]
    prev=initial_weights(c)
    mu=np.array([.008,.007,.003,.004,.004,.001])
    cov=np.diag([.0025,.002,.0002,.0004,.0012,.000001])
    w=optimize_weights(c,mu,cov,prev)
    assert abs(sum(w.values())-1)<1e-6
    assert w["cash"]+1e-8>=c.liquidity_reserve
    assert all(w[a]<1e-8 for a in c.restricted_assets)
