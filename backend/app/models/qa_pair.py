import uuid
from datetime import datetime

from sqlalchemy import Index, String, Text, DateTime, ForeignKey, func
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class QAPair(Base):
    __tablename__ = "qa_pair"
    __table_args__ = (
        Index("idx_qa_pair_kb_id", "kb_id"),
        Index("idx_qa_pair_category", "category"),
        Index("idx_qa_pair_updated_at", "updated_at"),
    )

    id: Mapped[str] = mapped_column(
        CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    kb_id: Mapped[str] = mapped_column(
        CHAR(36), ForeignKey("knowledge_base.id", ondelete="CASCADE"), nullable=False
    )
    question: Mapped[str] = mapped_column(Text, nullable=False, comment="问题")
    answer: Mapped[str] = mapped_column(Text, nullable=False, comment="答案")
    tags: Mapped[str | None] = mapped_column(String(500), comment="标签，逗号分隔")
    category: Mapped[str | None] = mapped_column(String(100), comment="分类")
    embedding_id: Mapped[str | None] = mapped_column(
        String(200), comment="Weaviate 中的 ID"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    knowledge_base: Mapped["KnowledgeBase"] = relationship(
        "KnowledgeBase", back_populates="qa_pairs"
    )
