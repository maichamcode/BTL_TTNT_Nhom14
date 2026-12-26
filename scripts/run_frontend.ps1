# Chạy frontend (Vite dev server) tại http://localhost:5173
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..\frontend")

if (-not (Test-Path "node_modules")) {
    throw "Chua cai npm dependencies. Chay .\scripts\setup_frontend.ps1 truoc."
}

Write-Host "Frontend: http://localhost:5173"
npm run dev