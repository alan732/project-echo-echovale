$Root = Split-Path -Parent $PSScriptRoot
Write-Host "Starting Echovale backend on http://127.0.0.1:8000 ..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-File", "$Root\scripts\run_backend.ps1"
Start-Sleep -Seconds 2
Write-Host "Starting Echovale frontend on http://127.0.0.1:5173 ..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-File", "$Root\scripts\run_frontend.ps1"
Write-Host "Open http://127.0.0.1:5173 in your browser." -ForegroundColor Green
