$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root
& "$Root\backend\.venv\Scripts\python.exe" "$Root\scripts\package_release.py"
