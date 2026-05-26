"""add document and document_chunk tables

Revision ID: 20260524_doc
Revises: 20260524120000
Create Date: 2026-05-24
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql

revision: str = "20260524_doc"
down_revision: Union[str, None] = "20260524120000"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "document",
        sa.Column("id", mysql.CHAR(36), primary_key=True),
        sa.Column("kb_id", mysql.CHAR(36), sa.ForeignKey("knowledge_base.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(500), nullable=False),
        sa.Column("file_name", sa.String(500), nullable=False),
        sa.Column("file_type", sa.String(20), nullable=False),
        sa.Column("file_size", sa.BigInteger(), default=0),
        sa.Column("file_path", sa.String(1000), nullable=True),
        sa.Column("content", sa.Text(), nullable=True),
        sa.Column("status", sa.String(20), default="processing"),
        sa.Column("chunk_count", sa.Integer(), default=0),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now()),
    )

    op.create_table(
        "document_chunk",
        sa.Column("id", mysql.CHAR(36), primary_key=True),
        sa.Column("document_id", mysql.CHAR(36), sa.ForeignKey("document.id", ondelete="CASCADE"), nullable=False),
        sa.Column("chunk_index", sa.Integer(), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("embedding_id", sa.String(200), nullable=True),
        sa.Column("token_count", sa.Integer(), default=0),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now()),
    )

    op.create_index("idx_dc_document_id", "document_chunk", ["document_id"])
    op.create_index("idx_dc_embedding_id", "document_chunk", ["embedding_id"])


def downgrade() -> None:
    op.drop_table("document_chunk")
    op.drop_table("document")
