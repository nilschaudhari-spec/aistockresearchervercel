param([Parameter(Mandatory=$true)][string]$BackupFile)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
if (-not (Test-Path $BackupFile)) { throw "Backup file not found: $BackupFile" }
Copy-Item $BackupFile "$Root\backend\stock_researcher.db" -Force
Write-Host "Restored SQLite database from $BackupFile"
