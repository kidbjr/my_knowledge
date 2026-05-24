import logging
from functools import lru_cache

from llama_index.embeddings.dashscope import DashScopeEmbedding

from app.core.config import settings

logger = logging.getLogger("myknowledge.embeddings")

_model_cache: DashScopeEmbedding | None = None


def _get_model() -> DashScopeEmbedding:
    global _model_cache
    if _model_cache is None:
        _model_cache = DashScopeEmbedding(
            model_name=settings.EMBEDDING_MODEL,
            api_key=settings.DASHSCOPE_API_KEY,
        )
    return _model_cache


def get_embedding(text: str) -> list[float]:
    model = _get_model()
    result = model.get_text_embedding(text)
    return result


def get_embeddings(texts: list[str]) -> list[list[float]]:
    model = _get_model()
    return model.get_text_embedding_batch(texts)
