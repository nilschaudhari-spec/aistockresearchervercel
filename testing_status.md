# Testing Status

| Suite | Command | Last Run | Result | Notes |
|---|---|---|---|---|
| Backend Unit, Integration, API, AI, WS & Security | `cd backend && .\.venv\Scripts\pytest.exe -v` | 2026-11-28 | PASSED (29/29) | Includes LangGraph human approval, WS, derivatives, regime, backtest corporate actions/benchmark, and `/metrics` |
| Frontend Unit, Typecheck & Build | `cd frontend && npm.cmd test && npm.cmd run lint && npm.cmd run build` | 2026-11-28 | PASSED (3/3 Vitest, 0 TS errors, 25 static pages built) | Playwright `e2e/smoke.spec.ts` configured; requires running frontend server + browser binary |
| Android Unit Tests & Debug APK | `cd android && .\gradlew.bat testDebugUnitTest assembleDebug --no-daemon` | 2026-11-28 | PASSED (`BUILD SUCCESSFUL`) | All 18 feature packages compiled; instrumentation `ComposeUiSmokeTest` requires emulator/device |
| Repo Structure & Compose YAML | `pytest tests/test_repo_structure.py` + PyYAML parse | 2026-11-28 | PASSED | Live Docker container runtime unavailable on host |
