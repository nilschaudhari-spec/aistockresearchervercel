#!/usr/bin/env bash
set -euo pipefail
BACKUP_FILE="${1:-}"
if [ -z "$BACKUP_FILE" ] || [ ! -f "$BACKUP_FILE" ]; then
  echo "Usage: $0 <backup_file>"
  exit 1
fi
if [[ "$BACKUP_FILE" == *.sql ]]; then
  psql "${SYNC_DATABASE_URL:?SYNC_DATABASE_URL required}" < "$BACKUP_FILE"
else
  cp "$BACKUP_FILE" backend/stock_researcher.db
fi
echo "Restore complete from $BACKUP_FILE"
