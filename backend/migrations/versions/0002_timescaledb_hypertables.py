"""TimescaleDB hypertable migration for time-series candles and market snapshots.

Revision ID: 0002_timescaledb_hypertables
Revises: 0001_initial
Create Date: 2026-11-28
"""

from alembic import op
from sqlalchemy import text

revision = "0002_timescaledb_hypertables"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        op.execute(
            text(
                "DO $$ BEGIN "
                "IF EXISTS (SELECT 1 FROM pg_extension WHERE extname = 'timescaledb') THEN "
                "PERFORM create_hypertable('candles', 'timestamp', if_not_exists => TRUE, migrate_data => TRUE); "
                "PERFORM create_hypertable('market_snapshots', 'timestamp', if_not_exists => TRUE, migrate_data => TRUE); "
                "END IF; END $$;"
            )
        )


def downgrade() -> None:
    # Hypertables remain standard tables on downgrade; no destructive drop performed.
    pass
