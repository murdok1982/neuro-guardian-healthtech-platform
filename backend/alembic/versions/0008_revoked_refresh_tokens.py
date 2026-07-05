"""add revoked_refresh_tokens table for persistent refresh token revocation

Revision ID: 0008
Revises: 0007
Create Date: 2026-07-05

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0008"
down_revision: Union[str, None] = "0007"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "revoked_refresh_tokens",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("jti", sa.String(), nullable=False),
        sa.Column("user_id", sa.String(), nullable=False),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_revoked_refresh_tokens_jti"),
        "revoked_refresh_tokens",
        ["jti"],
        unique=True,
    )
    op.create_index(
        op.f("ix_revoked_refresh_tokens_user_id"),
        "revoked_refresh_tokens",
        ["user_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        op.f("ix_revoked_refresh_tokens_user_id"),
        table_name="revoked_refresh_tokens",
    )
    op.drop_index(
        op.f("ix_revoked_refresh_tokens_jti"),
        table_name="revoked_refresh_tokens",
    )
    op.drop_table("revoked_refresh_tokens")
