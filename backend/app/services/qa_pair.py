import csv
import io
import logging

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.models.qa_pair import QAPair
from app.models.knowledge_base import KnowledgeBase
from app.schemas.qa_pair import QAPairCreate, QAPairUpdate
from app.services import vector_index as vi

logger = logging.getLogger("myknowledge.qa_pair")


def list_qa_pairs(
    db: Session,
    kb_id: str,
    *,
    skip: int = 0,
    limit: int = 50,
    search: str | None = None,
    category: str | None = None,
) -> tuple[list[QAPair], int]:
    q = db.query(QAPair).filter(QAPair.kb_id == kb_id)
    if search:
        q = q.filter(QAPair.question.contains(search))
    if category:
        q = q.filter(QAPair.category == category)
    total = q.count()
    items = (
        q.order_by(QAPair.updated_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return items, total


def get_qa(db: Session, qa_id: str) -> QAPair | None:
    return db.query(QAPair).filter(QAPair.id == qa_id).first()


def get_qa_or_404(db: Session, qa_id: str, *, kb_id: str | None = None) -> QAPair:
    qa = get_qa(db, qa_id)
    if not qa:
        raise NotFoundError("问答对不存在")
    if kb_id is not None and qa.kb_id != kb_id:
        raise NotFoundError("问答对不存在")
    return qa


def create_qa(db: Session, kb_id: str, data: QAPairCreate) -> QAPair:
    qa = QAPair(kb_id=kb_id, **data.model_dump())
    db.add(qa)
    db.commit()
    db.refresh(qa)

    # 向量化
    weaviate_id = vi.index_qa_pair(qa)
    if weaviate_id:
        qa.embedding_id = weaviate_id
        db.commit()
        db.refresh(qa)

    return qa


def update_qa(db: Session, qa: QAPair, data: QAPairUpdate) -> QAPair:
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(qa, k, v)
    db.commit()
    db.refresh(qa)

    # 重新向量化：先删旧向量，再索引
    if qa.embedding_id:
        vi.delete_qa_vector(qa.embedding_id)
    weaviate_id = vi.index_qa_pair(qa)
    if weaviate_id:
        qa.embedding_id = weaviate_id
        db.commit()
        db.refresh(qa)

    return qa


def delete_qa(db: Session, qa: QAPair) -> None:
    if qa.embedding_id:
        vi.delete_qa_vector(qa.embedding_id)
    db.delete(qa)
    db.commit()


def batch_import(
    db: Session,
    kb_id: str,
    file_content: str,
) -> tuple[int, list[str]]:
    """CSV 批量导入，返回 (成功数, 错误列表)"""
    reader = csv.DictReader(io.StringIO(file_content))
    if not reader.fieldnames:
        return 0, ["无法解析 CSV 文件头"]

    required = {"question", "answer"}
    if not required.issubset(set(f.lower() for f in reader.fieldnames)):
        return 0, [f"CSV 文件头必须包含 question 和 answer 列，当前列: {reader.fieldnames}"]

    created = 0
    errors: list[str] = []

    for i, row in enumerate(reader, start=2):
        question = (row.get("question") or row.get("问题") or "").strip()
        answer = (row.get("answer") or row.get("答案") or "").strip()

        if not question or not answer:
            errors.append(f"第 {i} 行: question 或 answer 为空，已跳过")
            continue

        tags = (row.get("tags") or row.get("标签") or "").strip() or None
        category = (row.get("category") or row.get("分类") or "").strip() or None

        qa = QAPair(kb_id=kb_id, question=question, answer=answer, tags=tags, category=category)
        db.add(qa)
        db.flush()  # 获取 qa.id

        weaviate_id = vi.index_qa_pair(qa)
        if weaviate_id:
            qa.embedding_id = weaviate_id

        created += 1

    db.commit()
    return created, errors
