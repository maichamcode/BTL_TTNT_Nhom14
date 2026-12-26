# Chạy backend (FastAPI + Uvicorn) tại http://localhost:8000
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..\backend")

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    throw "Chua co virtualenv. Chay .\scripts\setup_backend.ps1 truoc."
}

Write-Host "Backend: http://localhost:8000  (docs: /docs)"
& ".venv\Scripts\python.exe" -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000