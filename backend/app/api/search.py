from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.knowledge_base import KnowledgeBase
from app.schemas.base import api_response
from app.schemas.search import SearchRequest, SearchResultItem
from app.services import vector_index

router = APIRouter(tags=["检索"])

_require_auth = Depends(get_current_user)


def _enrich_kb_name(results: list[dict], db: Session) -> list[dict]:
    kb_cache: dict[str, str] = {}
    for r in results:
        kid = r.get("kb_id")
        if kid and kid not in kb_cache:
            kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == kid).first()
            kb_cache[kid] = kb.name if kb else "未知知识库"
        r["kb_name"] = kb_cache.get(kid, "")
    return results


@router.post("/kb/{kb_id}/search", dependencies=[_require_auth])
async def search_in_kb(
    kb_id: str,
    body: SearchRequest,
    db: Session = Depends(get_db),
):
    results = vector_index.search_in_kb(
        kb_id=kb_id,
        query=body.query,
        mode=body.mode,
        top_k=body.top_k,
    )
    results = _enrich_kb_name(results, db)
    return api_response(data={
        "items": [_to_item(r) for r in results],
        "total": len(results),
    })


@router.post("/search", dependencies=[_require_auth])
async def search_global(
    body: SearchRequest,
    db: Session = Depends(get_db),
):
    results = vector_index.search_all(
        query=body.query,
        kb_ids=body.kb_ids,
        mode=body.mode,
        top_k=body.top_k,
    )
    results = _enrich_kb_name(results, db)
    return api_response(data={
        "items": [_to_item(r) for r in results],
        "total": len(results),
    })


def _to_item(r: dict) -> dict:
    """Convert result dict to SearchResultItem, filling only relevant fields."""
    item = SearchResultItem(
        type=r.get("type", "qa"),
        kb_id=r.get("kb_id"),
        kb_name=r.get("kb_name"),
        score=r.get("score", 0),
        match_type=r.get("match_type"),
        qa_pair_id=r.get("qa_pair_id"),
        question=r.get("question"),
        answer=r.get("answer"),
        tags=r.get("tags"),
        category=r.get("category"),
        document_id=r.get("document_id"),
        title=r.get("title"),
        chunk_index=r.get("chunk_index"),
        content=r.get("content"),
    )
    return item.model_dump(exclude_none=True)
