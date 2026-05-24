from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.schemas.base import api_response
from app.schemas.qa_pair import QAPairCreate, QAPairOut, QAPairUpdate
from app.services import qa_pair as qa_service

router = APIRouter(tags=["问答对"])

_require_auth = Depends(get_current_user)


@router.get("/kb/{kb_id}/qa-pairs", dependencies=[_require_auth])
async def list_qa(
    kb_id: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    search: str | None = Query(None, description="按问题搜索"),
    category: str | None = Query(None),
    db: Session = Depends(get_db),
):
    items, total = qa_service.list_qa_pairs(
        db, kb_id, skip=skip, limit=limit, search=search, category=category
    )
    return api_response(data={
        "items": [QAPairOut.model_validate(item).model_dump(mode="json") for item in items],
        "total": total,
    })


@router.post("/kb/{kb_id}/qa-pairs", dependencies=[_require_auth])
async def create_qa(
    kb_id: str,
    body: QAPairCreate,
    db: Session = Depends(get_db),
):
    qa = qa_service.create_qa(db, kb_id, body)
    return api_response(data=QAPairOut.model_validate(qa).model_dump(mode="json"))


@router.get("/kb/{kb_id}/qa-pairs/{qa_id}", dependencies=[_require_auth])
async def get_qa(kb_id: str, qa_id: str, db: Session = Depends(get_db)):
    qa = qa_service.get_qa(db, qa_id)
    if not qa or qa.kb_id != kb_id:
        raise HTTPException(status_code=404, detail="问答对不存在")
    return api_response(data=QAPairOut.model_validate(qa).model_dump(mode="json"))


@router.put("/kb/{kb_id}/qa-pairs/{qa_id}", dependencies=[_require_auth])
async def update_qa(
    kb_id: str,
    qa_id: str,
    body: QAPairUpdate,
    db: Session = Depends(get_db),
):
    qa = qa_service.get_qa(db, qa_id)
    if not qa or qa.kb_id != kb_id:
        raise HTTPException(status_code=404, detail="问答对不存在")
    qa = qa_service.update_qa(db, qa, body)
    return api_response(data=QAPairOut.model_validate(qa).model_dump(mode="json"))


@router.delete("/kb/{kb_id}/qa-pairs/{qa_id}", dependencies=[_require_auth])
async def delete_qa(kb_id: str, qa_id: str, db: Session = Depends(get_db)):
    qa = qa_service.get_qa(db, qa_id)
    if not qa or qa.kb_id != kb_id:
        raise HTTPException(status_code=404, detail="问答对不存在")
    qa_service.delete_qa(db, qa)
    return api_response(message="删除成功")


@router.post("/kb/{kb_id}/qa-pairs/batch", dependencies=[_require_auth])
async def batch_import_qa(
    kb_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="仅支持 .csv 文件")

    content = await file.read()
    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError:
        try:
            text = content.decode("gbk")
        except UnicodeDecodeError:
            raise HTTPException(status_code=400, detail="无法解析文件编码，请使用 UTF-8 或 GBK")

    created, errors = qa_service.batch_import(db, kb_id, text)
    return api_response(data={"created": created, "errors": errors})
