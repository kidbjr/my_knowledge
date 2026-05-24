from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.qa_pair import QAPair
from app.schemas.base import api_response
from app.schemas.knowledge_base import (
    KnowledgeBaseCreate,
    KnowledgeBaseOut,
    KnowledgeBaseUpdate,
)
from app.services import knowledge_base as kb_service
from app.services import vector_index as vi

router = APIRouter(prefix="/knowledge-bases", tags=["知识库"])

_require_auth = Depends(get_current_user)


def _to_out(kb) -> dict:
    """ORM 对象转 KnowledgeBaseOut dict，补全 qa_count"""
    d = KnowledgeBaseOut.model_validate(kb).model_dump(mode="json")
    qa_pairs = getattr(kb, "qa_pairs", None)
    d["qa_count"] = len(qa_pairs) if qa_pairs else 0
    return d


@router.get("", dependencies=[_require_auth])
async def list_kb(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    search: str | None = Query(None),
    db: Session = Depends(get_db),
):
    items, total = kb_service.list_kbs(db, skip=skip, limit=limit, search=search)
    return api_response(data={
        "items": [_to_out(item) for item in items],
        "total": total,
    })


@router.post("", dependencies=[_require_auth])
async def create_kb(
    body: KnowledgeBaseCreate,
    db: Session = Depends(get_db),
):
    kb = kb_service.create_kb(db, body)
    return api_response(data=_to_out(kb))


@router.get("/{kb_id}", dependencies=[_require_auth])
async def get_kb(kb_id: str, db: Session = Depends(get_db)):
    kb = kb_service.get_kb(db, kb_id)
    if not kb:
        raise HTTPException(status_code=404, detail="知识库不存在")
    return api_response(data=_to_out(kb))


@router.put("/{kb_id}", dependencies=[_require_auth])
async def update_kb(
    kb_id: str,
    body: KnowledgeBaseUpdate,
    db: Session = Depends(get_db),
):
    kb = kb_service.get_kb(db, kb_id)
    if not kb:
        raise HTTPException(status_code=404, detail="知识库不存在")
    kb = kb_service.update_kb(db, kb, body)
    return api_response(data=_to_out(kb))


@router.delete("/{kb_id}", dependencies=[_require_auth])
async def delete_kb(kb_id: str, db: Session = Depends(get_db)):
    kb = kb_service.get_kb(db, kb_id)
    if not kb:
        raise HTTPException(status_code=404, detail="知识库不存在")
    kb_service.delete_kb(db, kb)
    return api_response(message="删除成功")


@router.post("/{kb_id}/reindex", dependencies=[_require_auth])
async def reindex_kb(kb_id: str, db: Session = Depends(get_db)):
    kb = kb_service.get_kb(db, kb_id)
    if not kb:
        raise HTTPException(status_code=404, detail="知识库不存在")

    qa_pairs = db.query(QAPair).filter(QAPair.kb_id == kb_id).all()

    indexed = 0
    errors = 0
    for qa in qa_pairs:
        try:
            if qa.embedding_id:
                vi.delete_qa_vector(qa.embedding_id)
            weaviate_id = vi.index_qa_pair(qa)
            if weaviate_id:
                qa.embedding_id = weaviate_id
                indexed += 1
            else:
                errors += 1
        except Exception:
            errors += 1

    db.commit()
    return api_response(data={"indexed": indexed, "errors": errors, "total": len(qa_pairs)})
