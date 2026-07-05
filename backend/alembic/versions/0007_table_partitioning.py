"""Add table partitioning for location_events and medication_logs

Revision ID: 0007
Revises: 0006
Create Date: 2026-07-05
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

revision: str = "0007"
down_revision: Union[str, None] = "0006"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create partitioned location_events table by month
    op.execute("""
        CREATE TABLE IF NOT EXISTS location_events (
            id VARCHAR NOT NULL,
            patient_id VARCHAR NOT NULL,
            lat DOUBLE PRECISION NOT NULL,
            lng DOUBLE PRECISION NOT NULL,
            recorded_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
            PRIMARY KEY (id, recorded_at)
        ) PARTITION BY RANGE (recorded_at)
    """)

    # Create initial partitions for current and next months
    op.execute("""
        CREATE TABLE IF NOT EXISTS location_events_202607 PARTITION OF location_events
        FOR VALUES FROM ('2026-07-01') TO ('2026-08-01')
    """)
    op.execute("""
        CREATE TABLE IF NOT EXISTS location_events_202608 PARTITION OF location_events
        FOR VALUES FROM ('2026-08-01') TO ('2026-09-01')
    """)

    # Index on patient_id for partitioned table
    op.create_index(
        "ix_location_events_patient_id",
        "location_events",
        ["patient_id"],
    )

    # Convert medication_logs to partitioned by month if PostgreSQL
    op.execute("""
        CREATE TABLE IF NOT EXISTS medication_logs_partitioned (
            LIKE medication_logs INCLUDING ALL,
            recorded_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
            PRIMARY KEY (id, recorded_at)
        ) PARTITION BY RANGE (recorded_at)
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS medication_logs_202607 PARTITION OF medication_logs_partitioned
        FOR VALUES FROM ('2026-07-01') TO ('2026-08-01')
    """)
    op.execute("""
        CREATE TABLE IF NOT EXISTS medication_logs_202608 PARTITION OF medication_logs_partitioned
        FOR VALUES FROM ('2026-08-01') TO ('2026-09-01')
    """)


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS medication_logs_202608 CASCADE")
    op.execute("DROP TABLE IF EXISTS medication_logs_202607 CASCADE")
    op.execute("DROP TABLE IF EXISTS medication_logs_partitioned CASCADE")
    op.execute("DROP TABLE IF EXISTS location_events_202608 CASCADE")
    op.execute("DROP TABLE IF EXISTS location_events_202607 CASCADE")
    op.execute("DROP TABLE IF EXISTS location_events CASCADE")
