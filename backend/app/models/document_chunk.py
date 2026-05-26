import uuid
from datetime import datetime

from sqlalchemy import Index, String, Text, DateTime, ForeignKey, Integer, func
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class DocumentChunk(Base):
    __tablename__ = "document_chunk"
    __table_args__ = (
        Index("idx_dc_document_id", "document_id"),
        Index("idx_dc_embedding_id", "embedding_id"),
    )

    id: Mapped[str] = mapped_column(
        CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    document_id: Mapped[str] = mapped_column(
        CHAR(36), ForeignKey("document.id", ondelete="CASCADE"), nullable=False
    )
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False, comment="分块序号")
    content: Mapped[str] = mapped_column(Text, nullable=False, comment="分块文本")
    embedding_id: Mapped[str | None] = mapped_column(
        String(200), comment="Weaviate 中的 ID"
    )
    token_count: Mapped[int] = mapped_column(Integer, default=0, comment="估算 token 数")
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )

    document: Mapped["Document"] = relationship(
        "Document", back_populates="chunks"
    )
