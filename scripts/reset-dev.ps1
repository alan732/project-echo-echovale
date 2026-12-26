param([switch]$Confirm)
$Root = Split-Path -Parent $PSScriptRoot
if (-not $Confirm) {
    Write-Host "This deletes the development SQLite database (data\echovale_v1.db). Re-run with -Confirm to proceed." -ForegroundColor Red
    exit 1
}
& "$PSScriptRoot\stop.ps1"
Remove-Item "$Root\data\echovale_v1.db*" -Force -ErrorAction SilentlyContinue
Set-Location "$Root\backend"
& .\.venv\Scripts\alembic upgrade head
Write-Host "Development database reset and migrated cleanly." -ForegroundColor Green
