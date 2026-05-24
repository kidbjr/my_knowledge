"""add secondary indexes on qa_pair"""

from typing import Sequence, Union

from alembic import op
from sqlalchemy import text

revision: str = "20260524120000"
down_revision: Union[str, None] = "20260521203449"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_index("idx_qa_pair_kb_id", "qa_pair", ["kb_id"])
    op.create_index("idx_qa_pair_category", "qa_pair", ["category"])
    op.create_index("idx_qa_pair_updated_at", "qa_pair", ["updated_at"])


def downgrade() -> None:
    op.drop_index("idx_qa_pair_updated_at", table_name="qa_pair")
    op.drop_index("idx_qa_pair_category", table_name="qa_pair")
    op.drop_index("idx_qa_pair_kb_id", table_name="qa_pair")
