#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

(cd backend && ./.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload) &
BACK_PID=$!
(cd frontend && npm run dev) &
FRONT_PID=$!

trap "kill $BACK_PID $FRONT_PID 2>/dev/null || true" EXIT
wait
