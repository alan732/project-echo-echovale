Write-Host "Stopping PROJECT ECHO processes on ports 8000 & 5173..." -ForegroundColor Yellow
Get-NetTCPConnection -LocalPort 8000,5173 -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique | ForEach-Object {
    Stop-Process -Id $_ -Force -ErrorAction SilentlyContinue
    Write-Host "Stopped PID $_"
}
Write-Host "Done." -ForegroundColor Green
