from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.models.knowledge_base import KnowledgeBase
from app.schemas.knowledge_base import KnowledgeBaseCreate, KnowledgeBaseUpdate


def list_kbs(
    db: Session, *, skip: int = 0, limit: int = 20, search: str | None = None
) -> tuple[list[KnowledgeBase], int]:
    q = db.query(KnowledgeBase)
    if search:
        q = q.filter(KnowledgeBase.name.contains(search))
    total = q.count()
    items = (
        q.order_by(KnowledgeBase.updated_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return items, total


def get_kb(db: Session, kb_id: str) -> KnowledgeBase | None:
    return db.query(KnowledgeBase).filter(KnowledgeBase.id == kb_id).first()


def get_kb_or_404(db: Session, kb_id: str) -> KnowledgeBase:
    kb = get_kb(db, kb_id)
    if not kb:
        raise NotFoundError("知识库不存在")
    return kb


def create_kb(db: Session, data: KnowledgeBaseCreate) -> KnowledgeBase:
    kb = KnowledgeBase(**data.model_dump())
    db.add(kb)
    db.commit()
    db.refresh(kb)
    return kb


def update_kb(db: Session, kb: KnowledgeBase, data: KnowledgeBaseUpdate) -> KnowledgeBase:
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(kb, k, v)
    db.commit()
    db.refresh(kb)
    return kb


def delete_kb(db: Session, kb: KnowledgeBase) -> None:
    db.delete(kb)
    db.commit()
