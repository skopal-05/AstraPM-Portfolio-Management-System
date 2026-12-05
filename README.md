# AstraPM 2.0 — Autonomous Portfolio Management System
**Yubi Engineering Campus Challenge · Problem Statement 5**

AstraPM is an auditable multi-agent portfolio-management simulation for 50 client mandates over 24 monthly periods. It combines constrained mean-variance portfolio construction, risk and suitability controls, a fail-closed compliance gateway, idempotent order execution, stress testing, and an interactive institutional-style dashboard.

> Educational engineering simulation only. All market returns and client profiles are synthetic. It is not investment advice and is not connected to real client accounts or brokers.

## Highlights

- 50 heterogeneous client mandates with risk tier, horizon, liquidity reserve, and restricted assets.
- Six asset classes: India equity, global equity, government bonds, corporate bonds, gold, and cash.
- Deterministic market generator with base, rally, and stress regimes.
- Multi-agent workflow: market regime, research, portfolio construction, risk, suitability, compliance, and execution.
- Projected-gradient constrained mean-variance optimizer with long-only, concentration, equity exposure, liquidity, and mandate restrictions.
- Independent fail-closed compliance gateway; portfolio agents cannot authorize their own trades.
- Idempotent order IDs, order lifecycle, transaction costs, and immutable-in-run audit events.
- Portfolio metrics: CAGR, annualized volatility, Sharpe, Sortino, max drawdown, historical VaR/CVaR, turnover, costs, and benchmark-relative return.
- Scenario lab: equity shock, rate shock, and liquidity shock.
- FastAPI endpoints, Plotly/Streamlit dashboard, downloadable CSV audit outputs, and automated tests.

## Quick start — Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m src.main
```

The one-command routine runs the full deterministic simulation and writes reports to `artifacts/`.

### Dashboard

```powershell
python -m streamlit run dashboard.py
```

Open `http://localhost:8501`.

### API

```powershell
python -m uvicorn src.api:app --reload
```

Open `http://127.0.0.1:8000/docs`.

### Tests

```powershell
python -m pytest -q
```

### Docker

```bash
docker build -t astrapm .
docker run --rm -v "$(pwd)/artifacts:/app/artifacts" astrapm
```

## Architecture

```text
Client Mandates + Synthetic Market Data
                 |
        Market Regime Agent
                 |
          Research Agent
                 |
     Portfolio Construction Agent
       (constrained optimizer)
                 |
          Risk Agent
                 |
       Suitability Agent
                 |
   Independent Compliance Gateway
          (fail closed)
                 |
       Idempotent Execution
                 |
     Accounting + Audit Ledger
                 |
       Metrics / Stress Lab / API
                 |
        Streamlit Dashboard
```

## Optimization formulation

For each account, the constructor approximately maximizes:

`12 * mu' w - lambda * 12 * w' Sigma w - transaction_cost * ||w - w_prev||_1`

subject to:
- `sum(w) = 1`
- `0 <= w_i <= asset_cap_i`
- restricted assets have `w_i = 0`
- cash weight is at least the mandate liquidity reserve
- equity exposure is bounded by the client's risk tier

The solver uses projected gradient ascent with a box-simplex projection. It is deterministic and dependency-light. It is an interpretable approximation, not a claim of globally optimal production portfolio construction.

## Non-negotiable invariants

1. Every accepted target has finite, non-negative weights summing to one within tolerance.
2. Client-restricted assets cannot appear in accepted allocations.
3. Cash reserve, per-asset concentration, and equity exposure limits are checked independently at the gateway.
4. Invalid, incomplete, or non-finite instructions fail closed.
5. An order ID is executed at most once.
6. A rejected order does not mutate holdings.
7. Each account is isolated; one account's failure does not authorize or corrupt another account.
8. Audit records include the decision outcome and reason for every monthly order decision.

## Repository map

```text
AstraPM_2_0/
├── README.md
├── SUBMISSION.md
├── requirements.txt
├── Dockerfile
├── dashboard.py
├── src/
│   ├── config.py
│   ├── models.py
│   ├── market.py
│   ├── optimizer.py
│   ├── agents.py
│   ├── compliance.py
│   ├── execution.py
│   ├── metrics.py
│   ├── stress.py
│   ├── engine.py
│   ├── reporting.py
│   ├── main.py
│   └── api.py
└── tests/
```

## AI assistance audit

AI assistance was used for initial code scaffolding, documentation, and test ideation. The candidate must rerun the tests, inspect generated metrics, and disclose all tools actually used. Example failure modes to discuss only after independently verifying them: floating-point weight drift (handled by simplex projection plus sum-to-one tests) and duplicate order retries (handled by the idempotency registry). Do not claim a benchmark or production guarantee that has not been measured.

## Before submission

- Replace candidate placeholders in `SUBMISSION.md`.
- Run the full tests on the submission machine.
- Capture actual runtime and metric outputs from `artifacts/summary.json`.
- Review the model assumptions and be able to explain the optimizer, policy gateway, and tests.
- Push the final repository before the challenge cutoff and record the exact commit SHA.


## Final verification and benchmark commands

```powershell
python -m pytest -q
python benchmarks.py
```

`benchmarks.py` reports wall-clock runtime and amortized throughput. It deliberately does not fabricate p50/p95/p99 latency from aggregate runtime; true per-order latency percentiles require per-order instrumentation on the target environment.

## Final submission checklist

- Fill candidate name, roll number, repository URL, and exact commit SHA in `SUBMISSION.md`.
- Record the actual benchmark output and environment details.
- Review and disclose the actual AI tools used.
- Run tests from a clean environment and confirm Docker build/run on the evaluation machine.
- Do not claim production readiness: persistence, authentication, policy versioning, and broker integration are outside this simulation.


The one-command PowerShell routine is `./run.ps1`. The simulation is designed to complete within the assignment's three-minute sample-data window; verify runtime on the target evaluation environment.
