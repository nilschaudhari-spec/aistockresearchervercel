$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location "$Root\android"
.\gradlew.bat testDebugUnitTest assembleDebug --no-daemon
