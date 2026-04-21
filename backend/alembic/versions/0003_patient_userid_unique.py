"""Add UNIQUE constraint on patients.user_id to prevent duplicate Patient records.

Revision ID: 0003
Revises: 0002
Create Date: 2026-04-21
"""
from alembic import op

revision: str = "0003"
down_revision: str = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_unique_constraint("uq_patients_user_id", "patients", ["user_id"])


def downgrade() -> None:
    op.drop_constraint("uq_patients_user_id", "patients", type_="unique")
