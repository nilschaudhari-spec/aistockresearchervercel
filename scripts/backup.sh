#!/usr/bin/env bash
set -euo pipefail
mkdir -p backups
STAMP=$(date +%Y%m%d_%H%M%S)
if [ -n "${DATABASE_URL:-}" ] && [[ "${DATABASE_URL}" == postgresql* ]]; then
  pg_dump "${DATABASE_URL}" > "backups/stock_researcher_${STAMP}.sql"
  echo "PostgreSQL backup written to backups/stock_researcher_${STAMP}.sql"
elif [ -f backend/stock_researcher.db ]; then
  cp backend/stock_researcher.db "backups/stock_researcher_${STAMP}.db"
  echo "SQLite backup written to backups/stock_researcher_${STAMP}.db"
else
  echo "No local database file or PostgreSQL connection found."
fi
