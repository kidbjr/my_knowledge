import logging
import os
import uuid

from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import NotFoundError
from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.services.document_chunker import chunk_text
from app.services.document_index import (
    delete_document_vectors,
    index_document_chunks,
)
from app.services.document_parser import parse_file

logger = logging.getLogger("myknowledge.document_service")

ALLOWED_TYPES = {"pdf", "txt", "md", "docx", "html"}


def _storage_dir(kb_id: str) -> str:
    path = os.path.join(settings.STORAGE_PATH, kb_id)
    os.makedirs(path, exist_ok=True)
    return path


def create_document(db: Session, kb_id: str, file: UploadFile) -> Document:
    """Upload, parse, chunk, vectorize a document. Returns the Document record."""
    ext = _get_extension(file.filename)
    if ext not in ALLOWED_TYPES:
        raise ValueError(f"不支持的文件类型: .{ext}，支持: {', '.join(sorted(ALLOWED_TYPES))}")

    doc_id = str(uuid.uuid4())
    safe_name = f"{doc_id}.{ext}"
    file_path = os.path.join(_storage_dir(kb_id), safe_name)

    # Save file
    content_bytes = file.file.read()
    with open(file_path, "wb") as f:
        f.write(content_bytes)

    # Create DB record (status=processing)
    title = os.path.splitext(file.filename)[0]
    document = Document(
        id=doc_id,
        kb_id=kb_id,
        title=title,
        file_name=file.filename,
        file_type=ext,
        file_size=len(content_bytes),
        file_path=file_path,
        status="processing",
    )
    db.add(document)
    db.commit()
    db.refresh(document)

    # Parse, chunk, index
    try:
        text = parse_file(file_path, ext)
        document.content = text

        chunks_text = chunk_text(text)
        chunks: list[DocumentChunk] = []
        for i, ct in enumerate(chunks_text):
            chunk = DocumentChunk(
                id=str(uuid.uuid4()),
                document_id=doc_id,
                chunk_index=i,
                content=ct,
                token_count=len(ct),
            )
            db.add(chunk)
            chunks.append(chunk)

        db.commit()

        # Index in Weaviate
        weaviate_ids = index_document_chunks(chunks, document)

        # Update embedding_ids
        for chunk, wid in zip(chunks, weaviate_ids):
            if wid:
                chunk.embedding_id = wid

        document.chunk_count = len(chunks)
        document.status = "ready"
        db.commit()
        db.refresh(document)

        logger.info(f"文档处理完成: {document.id}, {document.chunk_count} 块")
        return document

    except Exception:
        logger.exception(f"文档处理失败: {doc_id}")
        document.status = "error"
        db.commit()
        return document


def list_documents(
    db: Session, kb_id: str, skip: int = 0, limit: int = 20
) -> tuple[list[Document], int]:
    q = db.query(Document).filter(Document.kb_id == kb_id)
    total = q.count()
    items = q.order_by(Document.created_at.desc()).offset(skip).limit(limit).all()
    return items, total


def get_document(db: Session, doc_id: str) -> Document | None:
    return db.query(Document).filter(Document.id == doc_id).first()


def get_document_or_404(db: Session, doc_id: str, kb_id: str | None = None) -> Document:
    doc = get_document(db, doc_id)
    if doc is None:
        raise NotFoundError(f"文档 {doc_id} 不存在")
    if kb_id is not None and doc.kb_id != kb_id:
        raise NotFoundError(f"文档 {doc_id} 不属于知识库 {kb_id}")
    return doc


def delete_document(db: Session, document: Document) -> None:
    # Delete Weaviate vectors
    delete_document_vectors(document.id)

    # Delete local file
    if document.file_path and os.path.exists(document.file_path):
        try:
            os.remove(document.file_path)
        except OSError:
            logger.warning(f"删除文件失败: {document.file_path}")

    db.delete(document)
    db.commit()


def reprocess_document(db: Session, document: Document) -> Document:
    """Re-parse, re-chunk, and re-index a document."""
    if document.file_path is None or not os.path.exists(document.file_path):
        raise NotFoundError("文档文件不存在，无法重新处理")

    # Delete old vectors
    delete_document_vectors(document.id)

    # Delete old chunks
    db.query(DocumentChunk).filter(DocumentChunk.document_id == document.id).delete()
    db.commit()

    document.status = "processing"
    db.commit()

    try:
        text = parse_file(document.file_path, document.file_type)
        document.content = text

        chunks_text = chunk_text(text)
        chunks: list[DocumentChunk] = []
        for i, ct in enumerate(chunks_text):
            chunk = DocumentChunk(
                id=str(uuid.uuid4()),
                document_id=document.id,
                chunk_index=i,
                content=ct,
                token_count=len(ct),
            )
            db.add(chunk)
            chunks.append(chunk)

        db.commit()

        weaviate_ids = index_document_chunks(chunks, document)

        for chunk, wid in zip(chunks, weaviate_ids):
            if wid:
                chunk.embedding_id = wid

        document.chunk_count = len(chunks)
        document.status = "ready"
        db.commit()
        db.refresh(document)

        logger.info(f"文档重新处理完成: {document.id}, {document.chunk_count} 块")
        return document

    except Exception:
        logger.exception(f"文档重新处理失败: {document.id}")
        document.status = "error"
        db.commit()
        return document


def _get_extension(filename: str | None) -> str:
    if not filename:
        return ""
    return os.path.splitext(filename)[1].lower().lstrip(".")
