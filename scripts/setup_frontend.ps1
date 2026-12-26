# Thiết lập frontend: cài npm dependencies
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..\frontend")

Write-Host "Cai npm dependencies..."
npm install --no-fund --no-audit
if ($LASTEXITCODE -ne 0) { throw "npm install that bai" }

Write-Host ""
Write-Host "Hoan tat. Chay frontend:"
Write-Host "  .\scripts\run_frontend.ps1"