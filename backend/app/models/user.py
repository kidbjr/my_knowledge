import uuid
from datetime import datetime

from sqlalchemy import String, DateTime, ForeignKey, func
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class User(Base):
    __tablename__ = "user"

    id: Mapped[str] = mapped_column(
        CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False, comment="邮箱"
    )
    hashed_password: Mapped[str | None] = mapped_column(
        String(255), nullable=True, comment="密码hash"
    )
    display_name: Mapped[str] = mapped_column(
        String(100), nullable=False, comment="显示名称"
    )
    role: Mapped[str] = mapped_column(
        String(20), default="member", comment="角色: admin | member"
    )
    status: Mapped[str] = mapped_column(
        String(20), default="invited", comment="状态: active | invited | disabled"
    )
    invited_by: Mapped[str | None] = mapped_column(
        CHAR(36), ForeignKey("user.id", ondelete="SET NULL"), nullable=True, comment="邀请人ID"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )
