$ErrorActionPreference = "Stop"

if (-not (Test-Path ".venv")) {
    python -m venv .venv
}

& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw "Dependency installation failed." }

& .\.venv\Scripts\python.exe -m src.main
if ($LASTEXITCODE -ne 0) { throw "AstraPM simulation failed." }
