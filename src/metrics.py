import numpy as np

def performance_metrics(values, returns, periods=12):
    v = np.asarray(values, dtype=float); r = np.asarray(returns, dtype=float)
    if len(v) < 2 or len(r) == 0:
        return {k: 0.0 for k in ("total_return","cagr","volatility","sharpe","sortino","max_drawdown","var_95","cvar_95")}
    total = float(v[-1]/v[0]-1)
    years = len(r)/periods
    cagr = float((v[-1]/v[0])**(1/years)-1) if v[-1] > 0 and years > 0 else -1.0
    vol = float(np.std(r, ddof=1)*np.sqrt(periods)) if len(r)>1 else 0.0
    downside = r[r < 0]
    downside_dev = float(np.sqrt(np.mean(downside**2))*np.sqrt(periods)) if len(downside) else 0.0
    annual_mean = float(np.mean(r)*periods)
    sharpe = annual_mean/vol if vol > 1e-12 else 0.0
    sortino = annual_mean/downside_dev if downside_dev > 1e-12 else 0.0
    dd = v/np.maximum.accumulate(v)-1
    var = float(-np.quantile(r, .05))
    tail = r[r <= np.quantile(r, .05)]
    cvar = float(-np.mean(tail)) if len(tail) else var
    return {"total_return":total,"cagr":cagr,"volatility":vol,"sharpe":float(sharpe),
            "sortino":float(sortino),"max_drawdown":float(np.min(dd)),
            "var_95":var,"cvar_95":cvar}
