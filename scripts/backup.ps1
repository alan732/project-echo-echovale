$Root = Split-Path -Parent $PSScriptRoot
$Src = Join-Path $Root "data\echovale_v1.db"
$DestDir = Join-Path $Root "data\backups"
New-Item -ItemType Directory -Force -Path $DestDir | Out-Null
$Stamp = Get-Date -Format "yyyyMMdd_HHmmss"
if (Test-Path $Src) {
    $Dst = Join-Path $DestDir "echovale_v1_$Stamp.db"
    Copy-Item $Src $Dst -Force
    Write-Host "Backup saved to $Dst" -ForegroundColor Green
} else {
    Write-Host "No database found at $Src" -ForegroundColor Yellow
}
