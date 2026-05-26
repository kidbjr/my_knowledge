"""add user table

Revision ID: 20260524_user
Revises: 20260524_doc
Create Date: 2026-05-24
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20260524_user"
down_revision: str | None = "20260524_doc"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # Drop old invitation table if it exists (from earlier iteration)
    op.execute("DROP TABLE IF EXISTS invitation")

    # Recreate user table to match current model
    op.drop_table("user", if_exists=True)
    op.create_table(
        "user",
        sa.Column("id", sa.CHAR(36), primary_key=True),
        sa.Column("email", sa.String(255), unique=True, nullable=False),
        sa.Column("hashed_password", sa.String(255), nullable=True),
        sa.Column("display_name", sa.String(100), nullable=False),
        sa.Column("role", sa.String(20), nullable=False, server_default="member"),
        sa.Column("status", sa.String(20), nullable=False, server_default="invited"),
        sa.Column("invited_by", sa.CHAR(36), sa.ForeignKey("user.id", ondelete="SET NULL"), nullable=True),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime, server_default=sa.func.now(), onupdate=sa.func.now()),
    )


def downgrade() -> None:
    op.drop_table("user", if_exists=True)
    op.execute("DROP TABLE IF EXISTS invitation")
