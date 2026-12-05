# Backup & Restore Procedures

- **Backup**: Run `./scripts/backup.ps1` (Windows) or `./scripts/backup.sh` (Linux/PostgreSQL `pg_dump`).
- **Restore**: Run `./scripts/restore.ps1 -BackupFile <path>` or `./scripts/restore.sh <path>`.
- Always verify restored schema integrity via `alembic current` and `/health`.
