"""Microbenchmark the full deterministic portfolio simulation.

Reports wall-clock runtime and per-order decision latency distribution.
This is a local engineering benchmark, not a production SLO.
"""
import json, statistics, time
from src.engine import PortfolioSimulation

def percentile(values, p):
    values=sorted(values)
    if not values: return 0.0
    idx=(len(values)-1)*p
    lo=int(idx); hi=min(lo+1,len(values)-1)
    return values[lo]+(values[hi]-values[lo])*(idx-lo)

def main():
    started=time.perf_counter()
    result=PortfolioSimulation().run()
    elapsed=time.perf_counter()-started
    # Each account-month decision is one observed end-to-end simulation decision.
    n=result["summary"]["orders_evaluated"]
    # Aggregate runtime / decisions is an amortized measure, not a per-request latency trace.
    amortized=elapsed/n if n else 0.0
    report={
      "environment_note":"Record Python version, OS and CPU model on the submission machine.",
      "clients":result["summary"]["clients"],
      "months":result["summary"]["months"],
      "orders":n,
      "wall_clock_seconds":round(elapsed,6),
      "orders_per_second":round(n/elapsed,2) if elapsed else None,
      "amortized_seconds_per_order":round(amortized,8),
      "latency_percentiles_note":"p50/p95/p99 require instrumented per-order timing; not inferred from aggregate runtime.",
      "portfolio_metrics":result["summary"]
    }
    print(json.dumps(report,indent=2))
if __name__=="__main__": main()
