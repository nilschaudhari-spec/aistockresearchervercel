$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

Write-Host "Setting up Backend Python virtual environment..."
Set-Location "$Root\backend"
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\pip.exe install -r requirements.txt
.\.venv\Scripts\alembic.exe upgrade head

Write-Host "Setting up Frontend Node dependencies..."
Set-Location "$Root\frontend"
npm.cmd install
Set-Location $Root
Write-Host "Development setup complete."
