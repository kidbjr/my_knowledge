import hashlib
import logging
import threading

from llama_index.embeddings.dashscope import DashScopeEmbedding
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from app.core.config import settings

logger = logging.getLogger("myknowledge.embeddings")

_model_cache: DashScopeEmbedding | None = None
_model_lock = threading.Lock()

_embedding_cache: dict[str, list[float]] = {}
_cache_lock = threading.Lock()
_cache_max_size = 2048


def _get_model() -> DashScopeEmbedding:
    global _model_cache
    if _model_cache is None:
        with _model_lock:
            if _model_cache is None:
                _model_cache = DashScopeEmbedding(
                    model_name=settings.EMBEDDING_MODEL,
                    api_key=settings.DASHSCOPE_API_KEY,
                )
    return _model_cache


def _cache_key(text: str) -> str:
    return hashlib.md5(text.encode("utf-8")).hexdigest()


def _cached_or_fetch(text: str) -> list[float]:
    key = _cache_key(text)
    with _cache_lock:
        if key in _embedding_cache:
            return _embedding_cache[key]

    vector = _fetch_embedding(text)
    with _cache_lock:
        if len(_embedding_cache) >= _cache_max_size:
            _embedding_cache.clear()
        _embedding_cache[key] = vector
    return vector


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=1, max=10),
    retry=retry_if_exception_type(Exception),
    reraise=False,
)
def _fetch_embedding(text: str) -> list[float]:
    model = _get_model()
    return model.get_text_embedding(text)


def get_embedding(text: str) -> list[float]:
    try:
        return _cached_or_fetch(text)
    except Exception:
        logger.exception("获取 embedding 失败，返回空向量")
        return []


def get_embeddings(texts: list[str]) -> list[list[float]]:
    results: list[list[float]] = []
    for text in texts:
        results.append(get_embedding(text))
    return results
