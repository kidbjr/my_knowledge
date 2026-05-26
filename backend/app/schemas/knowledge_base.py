from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class KnowledgeBaseCreate(BaseModel):
    name: str
    description: Optional[str] = None
    icon: Optional[str] = None
    kb_type: str = "qa"


class KnowledgeBaseUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    icon: Optional[str] = None
    status: Optional[str] = None


class KnowledgeBaseOut(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    icon: Optional[str] = None
    kb_type: str
    status: str
    created_at: datetime
    updated_at: datetime
    qa_count: int = 0
    doc_count: int = 0

    model_config = {"from_attributes": True}
