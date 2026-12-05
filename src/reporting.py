from pathlib import Path
import json
import pandas as pd

def write_reports(result, output="artifacts"):
    p=Path(output); p.mkdir(parents=True,exist_ok=True)
    (p/"summary.json").write_text(json.dumps(result["summary"],indent=2),encoding="utf-8")
    for key, filename in [("monthly","monthly_performance.csv"),("clients","client_performance.csv"),
                          ("audit","order_audit.csv"),("agent_events","agent_decisions.csv"),
                          ("stress","stress_results.csv")]:
        pd.DataFrame(result[key]).to_csv(p/filename,index=False)
    return p
