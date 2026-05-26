import uuid
from datetime import datetime

from sqlalchemy import String, Text, DateTime, ForeignKey, Integer, BigInteger, func
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Document(Base):
    __tablename__ = "document"

    id: Mapped[str] = mapped_column(
        CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    kb_id: Mapped[str] = mapped_column(
        CHAR(36), ForeignKey("knowledge_base.id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(500), nullable=False, comment="文档标题")
    file_name: Mapped[str] = mapped_column(String(500), nullable=False, comment="原始文件名")
    file_type: Mapped[str] = mapped_column(
        String(20), nullable=False, comment="文件类型: pdf/txt/md/docx/html"
    )
    file_size: Mapped[int] = mapped_column(BigInteger, default=0, comment="文件大小(bytes)")
    file_path: Mapped[str | None] = mapped_column(String(1000), comment="本地存储路径")
    content: Mapped[str | None] = mapped_column(Text, comment="抽取的全文纯文本")
    status: Mapped[str] = mapped_column(
        String(20), default="processing", comment="状态: processing/ready/error"
    )
    chunk_count: Mapped[int] = mapped_column(Integer, default=0, comment="分块数量")
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    knowledge_base: Mapped["KnowledgeBase"] = relationship(
        "KnowledgeBase", back_populates="documents"
    )
    chunks: Mapped[list["DocumentChunk"]] = relationship(
        "DocumentChunk", back_populates="document", cascade="all, delete-orphan"
    )
