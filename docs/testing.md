# Testing Guide

- **Backend**: `cd backend && .\.venv\Scripts\pytest.exe -v` (unit, integration, API, AI agent boundaries, security).
- **Frontend**: `cd frontend && npm test && npm run lint && npm run build` (Vitest + TypeScript + Next.js production build).
- **Android**: `cd android && .\gradlew.bat testDebugUnitTest assembleDebug --no-daemon`.
- **Unified Runner**: `./scripts/run_tests.ps1` or `./scripts/run_tests.sh`.
