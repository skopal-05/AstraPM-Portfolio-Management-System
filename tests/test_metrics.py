from src.metrics import performance_metrics

def test_metrics_are_finite():
    m=performance_metrics([100,101,99,103],[.01,-.0198,.0404])
    assert all(abs(v)<100 for v in m.values())
    assert m["max_drawdown"]<=0
