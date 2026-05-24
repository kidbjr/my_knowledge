from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class QAPairCreate(BaseModel):
    question: str
    answer: str
    tags: Optional[str] = None
    category: Optional[str] = None


class QAPairUpdate(BaseModel):
    question: Optional[str] = None
    answer: Optional[str] = None
    tags: Optional[str] = None
    category: Optional[str] = None


class QAPairOut(BaseModel):
    id: str
    kb_id: str
    question: str
    answer: str
    tags: Optional[str] = None
    category: Optional[str] = None
    embedding_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
