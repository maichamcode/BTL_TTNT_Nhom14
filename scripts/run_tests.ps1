# Chạy toàn bộ test: backend (pytest) + frontend (vitest)
$ErrorActionPreference = "Stop"

Write-Host "=== Backend tests (pytest) ==="
Set-Location (Join-Path $PSScriptRoot "..\backend")
if (-not (Test-Path ".venv\Scripts\python.exe")) {
    throw "Chua co virtualenv backend. Chay .\scripts\setup_backend.ps1 truoc."
}
& ".venv\Scripts\python.exe" -m pytest -q
if ($LASTEXITCODE -ne 0) { throw "Backend tests that bai" }

Write-Host ""
Write-Host "=== Frontend tests (vitest) ==="
Set-Location (Join-Path $PSScriptRoot "..\frontend")
npm test
if ($LASTEXITCODE -ne 0) { throw "Frontend tests that bai" }

Write-Host ""
Write-Host "Tat ca tests da qua."