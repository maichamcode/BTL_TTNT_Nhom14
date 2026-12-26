# Thiết lập backend: tạo virtualenv + cài dependencies
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..\backend")

if (-not (Test-Path ".venv")) {
    Write-Host "Tao virtualenv..."
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw "Khong the tao venv. Kiem tra Python 3.11+ (python la Python 3.12)." }
}

$venvPython = Join-Path $PSScriptRoot "..\backend\.venv\Scripts\python.exe"
Write-Host "Cai dependencies (co the mat vai phut)..."
& $venvPython -m pip install --disable-pip-version-check -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw "pip install that bai" }

Write-Host ""
Write-Host "Hoan tat. Chay backend:"
Write-Host "  .\scripts\run_backend.ps1"