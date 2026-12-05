from fastapi import FastAPI
from .engine import PortfolioSimulation

app=FastAPI(title="AstraPM 2.0 API",version="2.0.0",
    description="Auditable multi-agent portfolio simulation")

@app.get("/health")
def health():
    return {"status":"ok","service":"AstraPM","version":"2.0.0"}

@app.post("/api/simulate")
def simulate():
    return PortfolioSimulation().run()["summary"]

@app.get("/api/clients")
def clients():
    return PortfolioSimulation().run()["clients"]

@app.get("/api/audit")
def audit():
    return PortfolioSimulation().run()["audit"]

@app.get("/api/stress")
def stress():
    return PortfolioSimulation().run()["stress"]
