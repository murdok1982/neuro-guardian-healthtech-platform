"""Add composite indexes for query optimization

Revision ID: 0005
Revises: 0004
Create Date: 2026-07-05
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0005"
down_revision: Union[str, None] = "0004"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Composite indexes for frequent filter queries
    op.create_index(
        "ix_patients_caregiver_status",
        "patients",
        ["caregiver_id", "last_known_status"],
    )
    op.create_index(
        "ix_medication_logs_medication_confirmed",
        "medication_logs",
        ["medication_id", "confirmed_at"],
    )
    op.create_index(
        "ix_caregiver_invitations_caregiver_status",
        "caregiver_invitations",
        ["caregiver_id", "status"],
    )
    # Index for patient lookups by user_id
    op.create_index(
        "ix_patients_user_id",
        "patients",
        ["user_id"],
    )


def downgrade() -> None:
    op.drop_index("ix_patients_user_id", table_name="patients")
    op.drop_index("ix_caregiver_invitations_caregiver_status", table_name="caregiver_invitations")
    op.drop_index("ix_medication_logs_medication_confirmed", table_name="medication_logs")
    op.drop_index("ix_patients_caregiver_status", table_name="patients")
