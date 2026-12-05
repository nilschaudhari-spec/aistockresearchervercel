$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
New-Item -ItemType Directory -Force -Path "$Root\backups" | Out-Null
$Stamp = Get-Date -Format "yyyyMMdd_HHmmss"
if (Test-Path "$Root\backend\stock_researcher.db") {
    Copy-Item "$Root\backend\stock_researcher.db" "$Root\backups\stock_researcher_$Stamp.db"
    Write-Host "SQLite backup written to backups\stock_researcher_$Stamp.db"
} else {
    Write-Host "No local SQLite DB found. For PostgreSQL, run pg_dump against SYNC_DATABASE_URL."
}
