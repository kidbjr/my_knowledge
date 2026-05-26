from pydantic import BaseModel


class SearchRequest(BaseModel):
    query: str
    mode: str = "hybrid"  # semantic | keyword | hybrid
    top_k: int = 10
    kb_ids: list[str] | None = None


class SearchResultItem(BaseModel):
    type: str  # "qa" | "document_chunk"
    kb_id: str | None = None
    kb_name: str | None = None
    score: float
    match_type: str | None = None

    # QA fields
    qa_pair_id: str | None = None
    question: str | None = None
    answer: str | None = None
    tags: str | None = None
    category: str | None = None

    # Document chunk fields
    document_id: str | None = None
    title: str | None = None
    chunk_index: int | None = None
    content: str | None = None
