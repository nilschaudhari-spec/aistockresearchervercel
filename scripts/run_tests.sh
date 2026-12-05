#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

echo "Running Backend pytest..."
(cd backend && ./.venv/bin/pytest -v)

echo "Running Frontend tests, typecheck & build..."
(cd frontend && npm test && npm run lint && npm run build)

if [ -f android/gradlew ]; then
  echo "Running Android unit tests..."
  (cd android && ./gradlew testDebugUnitTest --no-daemon)
fi
