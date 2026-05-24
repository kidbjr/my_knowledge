from pydantic import BaseModel


class SearchRequest(BaseModel):
    query: str
    mode: str = "hybrid"  # semantic | keyword | hybrid
    top_k: int = 10
    kb_ids: list[str] | None = None


class SearchResultItem(BaseModel):
    qa_pair_id: str
    kb_id: str | None = None
    kb_name: str | None = None
    question: str
    answer: str
    tags: str | None = None
    category: str | None = None
    score: float
