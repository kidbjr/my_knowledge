from fastapi import APIRouter, Depends, File, Query, UploadFile
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.schemas.base import api_response
from app.schemas.document import DocumentDetail, DocumentOut
from app.services import document_service

router = APIRouter(tags=["文档管理"])

_require_auth = Depends(get_current_user)


def _to_out(doc) -> dict:
    return DocumentOut.model_validate(doc).model_dump(mode="json")


def _to_detail(doc) -> dict:
    return DocumentDetail.model_validate(doc).model_dump(mode="json")


@router.get("/kb/{kb_id}/documents", dependencies=[_require_auth])
async def list_documents(
    kb_id: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    items, total = document_service.list_documents(db, kb_id, skip=skip, limit=limit)
    return api_response(data={
        "items": [_to_out(item) for item in items],
        "total": total,
    })


@router.post("/kb/{kb_id}/documents", dependencies=[_require_auth])
async def upload_document(
    kb_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    try:
        doc = document_service.create_document(db, kb_id, file)
    except ValueError as e:
        from app.core.exceptions import ValidationError
        raise ValidationError(str(e))

    return api_response(data=_to_out(doc))


@router.get("/kb/{kb_id}/documents/{doc_id}", dependencies=[_require_auth])
async def get_document(kb_id: str, doc_id: str, db: Session = Depends(get_db)):
    doc = document_service.get_document_or_404(db, doc_id, kb_id=kb_id)
    return api_response(data=_to_detail(doc))


@router.delete("/kb/{kb_id}/documents/{doc_id}", dependencies=[_require_auth])
async def delete_document(kb_id: str, doc_id: str, db: Session = Depends(get_db)):
    doc = document_service.get_document_or_404(db, doc_id, kb_id=kb_id)
    document_service.delete_document(db, doc)
    return api_response(message="删除成功")


@router.post("/kb/{kb_id}/documents/{doc_id}/reprocess", dependencies=[_require_auth])
async def reprocess_document(kb_id: str, doc_id: str, db: Session = Depends(get_db)):
    doc = document_service.get_document_or_404(db, doc_id, kb_id=kb_id)
    doc = document_service.reprocess_document(db, doc)
    return api_response(data=_to_out(doc))
