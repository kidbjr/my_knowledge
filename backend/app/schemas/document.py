from datetime import datetime

from pydantic import BaseModel


class DocumentChunkOut(BaseModel):
    id: str
    chunk_index: int
    content: str
    embedding_id: str | None = None
    token_count: int = 0

    model_config = {"from_attributes": True}


class DocumentOut(BaseModel):
    id: str
    kb_id: str
    title: str
    file_name: str
    file_type: str
    file_size: int
    status: str
    chunk_count: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class DocumentDetail(DocumentOut):
    chunks: list[DocumentChunkOut] = []
