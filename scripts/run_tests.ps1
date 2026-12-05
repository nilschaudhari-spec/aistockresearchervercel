$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot

Write-Host "=== Running Backend Pytest ==="
Set-Location "$Root\backend"
.\.venv\Scripts\pytest.exe -v
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "=== Running Frontend Tests, Typecheck & Build ==="
Set-Location "$Root\frontend"
npm.cmd test
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
npm.cmd run lint
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
npm.cmd run build
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

if (Test-Path "$Root\android\gradlew.bat") {
    Write-Host "=== Running Android Unit Tests ==="
    Set-Location "$Root\android"
    .\gradlew.bat testDebugUnitTest --no-daemon
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

Set-Location $Root
Write-Host "All test suites passed."
