#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
echo "Setting up Backend Python virtualenv..."
cd backend
python3 -m venv .venv
./.venv/bin/pip install --upgrade pip
./.venv/bin/pip install -r requirements.txt
./.venv/bin/alembic upgrade head
cd ..

echo "Setting up Frontend Node dependencies..."
cd frontend
npm install
cd ..

echo "Setup complete."
