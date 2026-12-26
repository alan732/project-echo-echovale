$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot

Write-Host "Setting up PROJECT ECHO backend..." -ForegroundColor Yellow
Set-Location "$Root\backend"
if (Get-Command uv -ErrorAction SilentlyContinue) {
    if (-not (Test-Path ".venv")) { uv venv .venv }
    uv pip install -r requirements.txt
} else {
    if (-not (Test-Path ".venv")) { python -m venv .venv }
    .\.venv\Scripts\pip install -r requirements.txt
}

if (-not (Test-Path ".env")) { Copy-Item ".env.example" ".env" }

Write-Host "Setting up PROJECT ECHO frontend..." -ForegroundColor Cyan
Set-Location "$Root\frontend"
npm install

Write-Host "Setup complete! Launch with .\scripts\run_dev.ps1" -ForegroundColor Green
