import logging
from urllib.parse import urlparse

import weaviate
from weaviate.classes.config import Configure, DataType, Property
from weaviate.collections.classes.config import VectorDistances

from app.core.config import settings

logger = logging.getLogger("myknowledge.weaviate")

_client: weaviate.WeaviateClient | None = None


def get_weaviate_client() -> weaviate.WeaviateClient:
    global _client
    if _client is None or not _client.is_connected():
        url = urlparse(settings.WEAVIATE_URL)
        _client = weaviate.connect_to_custom(
            http_host=url.hostname or "localhost",
            http_port=url.port or 8080,
            http_secure=False,
            grpc_host=url.hostname or "localhost",
            grpc_port=settings.WEAVIATE_GRPC_PORT,
            grpc_secure=False,
        )
        logger.info(
            "Weaviate 客户端已连接 (http=%s:%d, grpc=%s:%d)",
            url.hostname, url.port, url.hostname, settings.WEAVIATE_GRPC_PORT,
        )
    return _client


def _kb_entry_exists(client: weaviate.WeaviateClient) -> bool:
    return client.collections.exists("KBEntry")


def _document_chunk_exists(client: weaviate.WeaviateClient) -> bool:
    return client.collections.exists("DocumentChunk")


def init_schema() -> None:
    client = get_weaviate_client()

    if _kb_entry_exists(client):
        logger.info("KBEntry collection 已存在，跳过创建")
    else:
        client.collections.create(
            name="KBEntry",
            vectorizer_config=Configure.Vectorizer.none(),
            vector_index_config=Configure.VectorIndex.hnsw(
                distance_metric=VectorDistances.COSINE,
            ),
            inverted_index_config=Configure.inverted_index(
                bm25_b=0.75,
                bm25_k1=1.2,
                index_null_state=True,
                index_property_length=True,
                index_timestamps=True,
            ),
            properties=[
                Property(name="kb_id", data_type=DataType.UUID),
                Property(name="qa_pair_id", data_type=DataType.UUID),
                Property(name="type", data_type=DataType.TEXT),
                Property(name="content", data_type=DataType.TEXT),
                Property(name="question", data_type=DataType.TEXT),
                Property(name="answer", data_type=DataType.TEXT),
                Property(name="search_text", data_type=DataType.TEXT),
                Property(name="tags", data_type=DataType.TEXT, skip_vectorization=True),
                Property(name="category", data_type=DataType.TEXT, skip_vectorization=True),
            ],
        )
        logger.info("KBEntry collection 已创建 (BM25 enabled, 中文分词由 jieba 预处理)")

    if _document_chunk_exists(client):
        logger.info("DocumentChunk collection 已存在，跳过创建")
    else:
        client.collections.create(
            name="DocumentChunk",
            vectorizer_config=Configure.Vectorizer.none(),
            vector_index_config=Configure.VectorIndex.hnsw(
                distance_metric=VectorDistances.COSINE,
            ),
            inverted_index_config=Configure.inverted_index(
                bm25_b=0.75,
                bm25_k1=1.2,
                index_null_state=True,
                index_property_length=True,
                index_timestamps=True,
            ),
            properties=[
                Property(name="document_id", data_type=DataType.UUID),
                Property(name="kb_id", data_type=DataType.UUID),
                Property(name="chunk_index", data_type=DataType.INT),
                Property(name="content", data_type=DataType.TEXT),
                Property(name="search_text", data_type=DataType.TEXT),
                Property(name="title", data_type=DataType.TEXT, skip_vectorization=True),
                Property(name="file_type", data_type=DataType.TEXT, skip_vectorization=True),
            ],
        )
        logger.info("DocumentChunk collection 已创建 (BM25 enabled)")
