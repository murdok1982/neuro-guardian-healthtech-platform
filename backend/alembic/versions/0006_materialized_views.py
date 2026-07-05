"""Add materialized views for caregiver dashboard and medication adherence

Revision ID: 0006
Revises: 0005
Create Date: 2026-07-05
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0006"
down_revision: Union[str, None] = "0005"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("""
        CREATE MATERIALIZED VIEW IF NOT EXISTS caregiver_dashboard_summary AS
        SELECT
            u.id AS caregiver_id,
            COUNT(DISTINCT p.id) AS patient_count,
            COUNT(DISTINCT CASE WHEN p.last_known_status != 'OK' THEN p.id END) AS active_alerts,
            MAX(ml.confirmed_at) AS last_activity
        FROM users u
        LEFT JOIN patients p ON p.caregiver_id = u.id
        LEFT JOIN medications m ON m.patient_id = p.id
        LEFT JOIN medication_logs ml ON ml.medication_id = m.id
        WHERE u.is_caregiver = TRUE
        GROUP BY u.id
    """)
    op.create_index("ix_caregiver_dashboard_summary_id", "caregiver_dashboard_summary", ["caregiver_id"])

    op.execute("""
        CREATE MATERIALIZED VIEW IF NOT EXISTS medication_adherence AS
        SELECT
            p.id AS patient_id,
            m.id AS medication_id,
            m.name AS medication_name,
            COUNT(ml.id) AS total_logs,
            COUNT(CASE WHEN ml.status = 'confirmed' THEN 1 END) AS confirmed_count,
            CASE
                WHEN COUNT(ml.id) > 0
                THEN ROUND(100.0 * COUNT(CASE WHEN ml.status = 'confirmed' THEN 1 END) / COUNT(ml.id), 1)
                ELSE 0.0
            END AS adherence_pct
        FROM patients p
        JOIN medications m ON m.patient_id = p.id AND m.is_active = TRUE
        LEFT JOIN medication_logs ml ON ml.medication_id = m.id
        GROUP BY p.id, m.id, m.name
    """)
    op.create_index("ix_medication_adherence_patient", "medication_adherence", ["patient_id"])


def downgrade() -> None:
    op.execute("DROP MATERIALIZED VIEW IF EXISTS medication_adherence")
    op.execute("DROP MATERIALIZED VIEW IF EXISTS caregiver_dashboard_summary")
