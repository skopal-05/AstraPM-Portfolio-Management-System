import json, time
from .engine import PortfolioSimulation
from .reporting import write_reports

def main():
    t=time.perf_counter()
    result=PortfolioSimulation().run()
    elapsed=time.perf_counter()-t
    result["summary"]["runtime_seconds"]=round(elapsed,4)
    out=write_reports(result)
    print("\nASTRAPM 2.0 — SIMULATION COMPLETE")
    print("-"*48)
    for k,v in result["summary"].items(): print(f"{k:32s} {v}")
    print(f"\nReports: {out.resolve()}")

if __name__=="__main__": main()
