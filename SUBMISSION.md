# Problem 5 — Autonomous Portfolio Management System

**Candidate Name:** Kopal Sachan
**Institution & Roll Identifier:** VIT Vellore | 23BCE0238 
**GitHub Repository Link:** https://github.com/skopal-05/AstraPM-Portfolio-Management-System  
**Target Commit Hash:** 893f36ffe5e61154ba2b18c89e3ca85f2a8e2b0a

## 1. Problem Definition
AstraPM manages 50 distinct client mandates over a simulated 24-month horizon. Each mandate has a risk tier, investment horizon, liquidity reserve, and restricted assets. The engineering objective is to coordinate autonomous portfolio decisions while preventing unsuitable or prohibited trades from reaching execution.

## 2. Solution Approach with Use Case
For each monthly rebalance, market-regime and research agents derive market context and shrunk return/covariance estimates. A portfolio-construction agent computes a constrained target. Risk and suitability agents independently evaluate the recommendation. The execution gateway rechecks the risk verdict, suitability verdict, mandate policy, and order idempotency before accepting an order. Rejected orders leave holdings unchanged. The accounting and audit layers record the outcome.

## 3. User Interface Design
The Streamlit dashboard provides executive portfolio KPIs, client-level performance, portfolio trajectory versus a static benchmark, risk diagnostics, deterministic stress scenarios, agent decision traces, and downloadable execution audit records. FastAPI provides health, simulation, client, audit, and stress endpoints.

## 4. System Architecture & Technical Approach
The system uses Python, NumPy, Pandas, FastAPI, and Streamlit. Six synthetic asset classes are simulated under base, rally, and stress regimes. Portfolio construction approximately maximizes a mean-variance objective with a turnover penalty using projected gradient ascent and box-simplex projection. Constraints include long-only weights, per-asset caps, liquidity reserve, restricted assets, and risk-tier equity exposure. Market data is generated from a fixed seed for reproducibility, with tests using alternate seeds.

## 5. Invariants, Concurrency & Edge Conditions
Accepted weights must be finite, non-negative, sum to one, satisfy client restrictions, concentration limits, equity limits, and cash reserve. Risk and suitability approvals are required independently at the execution boundary. Duplicate order IDs are rejected under a thread lock. Invalid asset universes and malformed or non-finite values fail closed. Tests cover restricted assets, malformed weights, NaN/infinity, rejected risk/suitability decisions, duplicate concurrent submissions, client isolation, alternate seeds, deterministic reruns, and full 50-client / 24-month execution.

## 6. Empirical Benchmarks & Performance Metrics
Run `python -m src.main` for the deterministic full simulation and `python benchmarks.py` for wall-clock runtime and throughput. The simulator reports CAGR, volatility, Sharpe, Sortino, max drawdown, historical VaR/CVaR, benchmark return, execution counts, and stress losses. Actual output and environment details must be recorded from the final submission machine; no unmeasured p50/p95/p99 latency is claimed. All market data is synthetic and not predictive.

## 7. Trade-Off Analysis & Scalability Limits
The design favors deterministic, interpretable rules over opaque predictive models. Monthly batch processing supports reproducibility but is not an intraday execution architecture. At 10× account scale, account calculations can be partitioned by account ID, audit writes moved to a durable event stream, and independent portfolio calculations parallelized. A production version would require durable transactional storage, authentication, policy versioning, monitoring, and broker integration; the current in-memory simulator is not production trading infrastructure.

## 8. AI Assistance Audit Log
OpenAI ChatGPT (GPT-6) was used for initial scaffolding, code review, documentation, and test ideation. The candidate should add any other tools actually used. During review, an initial-allocation defect was identified: normalizing all asset weights after raising cash to the client's liquidity reserve could dilute cash below the required reserve and could exceed per-asset caps. The initialization was corrected to use the same box-simplex projection as the optimizer, and tests now verify mandate-feasible starting allocations. A second risk—duplicate concurrent retries—was addressed with a lock-protected idempotency registry and a concurrent duplicate-submission test. The candidate must review this diagnosis and disclose any additional defects found.
