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
    return api_response(data={
        "items": [SearchResultItem(**r).model_dump() for r in results],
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

    kb_cache: dict[str, str] = {}
    for r in results:
        kid = r.get("kb_id")
        if kid and kid not in kb_cache:
            kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == kid).first()
            kb_cache[kid] = kb.name if kb else "未知知识库"
        r["kb_name"] = kb_cache.get(kid, "")

    return api_response(data={
        "items": [SearchResultItem(**r).model_dump() for r in results],
        "total": len(results),
    })
