"""caregiver_invitations table and medication_logs confirmed_at index

Revision ID: 0002
Revises: 0001
Create Date: 2026-04-21

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "0002"
down_revision: Union[str, None] = "0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "caregiver_invitations",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("caregiver_id", sa.String(), nullable=False),
        sa.Column("patient_email", sa.String(), nullable=False),
        sa.Column(
            "status",
            sa.Enum("pending", "accepted", "rejected", name="invitationstatus"),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=True,
        ),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["caregiver_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_caregiver_invitations_caregiver_id"),
        "caregiver_invitations",
        ["caregiver_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_caregiver_invitations_patient_email"),
        "caregiver_invitations",
        ["patient_email"],
        unique=False,
    )

    op.create_index(
        op.f("ix_medication_logs_confirmed_at"),
        "medication_logs",
        ["confirmed_at"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        op.f("ix_medication_logs_confirmed_at"), table_name="medication_logs"
    )
    op.drop_index(
        op.f("ix_caregiver_invitations_patient_email"),
        table_name="caregiver_invitations",
    )
    op.drop_index(
        op.f("ix_caregiver_invitations_caregiver_id"),
        table_name="caregiver_invitations",
    )
    op.drop_table("caregiver_invitations")
    op.execute("DROP TYPE IF EXISTS invitationstatus")
