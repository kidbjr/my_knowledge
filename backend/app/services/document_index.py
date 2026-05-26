import logging
import uuid

import weaviate
from weaviate.collections.classes.grpc import HybridFusion, MetadataQuery

from app.embeddings import get_embedding
from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.utils.tokenizer import tokenize
from app.weaviate import get_weaviate_client

logger = logging.getLogger("myknowledge.document_index")

DOC_COLLECTION = "DocumentChunk"


def _get_doc_collection():
    client = get_weaviate_client()
    return client.collections.get(DOC_COLLECTION)


def index_document_chunks(
    chunks: list[DocumentChunk], document: Document
) -> list[str | None]:
    """Vectorize and index document chunks into Weaviate. Returns list of Weaviate UUIDs."""
    if not chunks:
        return []

    texts = [chunk.content for chunk in chunks]
    try:
        vectors = [get_embedding(t) for t in texts]
    except Exception:
        logger.exception("批量获取 document embedding 失败")
        return [None] * len(chunks)

    collection = _get_doc_collection()
    results: list[str | None] = []
    uuids = [uuid.uuid4() for _ in chunks]
    objects: list[dict] = []

    for i, chunk in enumerate(chunks):
        search_text = tokenize(texts[i])
        entry_uuid = uuids[i]
        results.append(str(entry_uuid))
        objects.append({
            "uuid": entry_uuid,
            "properties": {
                "document_id": uuid.UUID(document.id),
                "kb_id": uuid.UUID(document.kb_id),
                "chunk_index": chunk.chunk_index,
                "content": texts[i],
                "search_text": search_text,
                "title": document.title,
                "file_type": document.file_type,
            },
            "vector": vectors[i],
        })

    for obj in objects:
        try:
            collection.data.insert(
                uuid=obj["uuid"],
                properties=obj["properties"],
                vector=obj["vector"],
            )
        except Exception:
            logger.exception(f"写入 DocumentChunk 失败: chunk {obj['properties']['chunk_index']}")
            results[-1] = None

    logger.info(f"索引 {len(chunks)} 个文档块完成 (doc_id={document.id})")

    return results


def delete_document_vectors(document_id: str) -> bool:
    """Delete all Weaviate chunks for a given document."""
    try:
        collection = _get_doc_collection()
        doc_filter = weaviate.classes.query.Filter.by_property("document_id").equal(
            uuid.UUID(document_id)
        )
        collection.data.delete_many(where=doc_filter)
        logger.info(f"已从 Weaviate 删除文档 {document_id} 的所有块")
        return True
    except Exception:
        logger.exception(f"删除文档 {document_id} 向量失败")
        return False


def search_document_chunks(
    kb_id: str,
    query: str,
    mode: str = "hybrid",
    top_k: int = 10,
) -> list[dict]:
    """Search document chunks in a knowledge base."""
    collection = _get_doc_collection()
    kb_filter = weaviate.classes.query.Filter.by_property("kb_id").equal(
        uuid.UUID(kb_id)
    )

    if mode == "keyword":
        return _keyword_search_doc(collection, query, top_k, kb_filter)
    elif mode == "semantic":
        return _semantic_search_doc(collection, query, top_k, kb_filter)
    else:
        return _hybrid_search_doc(collection, query, top_k, kb_filter)


def _semantic_search_doc(collection, query, top_k, filters) -> list[dict]:
    try:
        query_vector = get_embedding(query)
    except Exception:
        logger.exception("生成查询向量失败")
        return []

    response = collection.query.near_vector(
        near_vector=query_vector,
        limit=top_k,
        filters=filters,
        return_metadata=MetadataQuery(distance=True),
    )
    return _format_doc_results(response.objects, "semantic")


def _keyword_search_doc(collection, query, top_k, filters) -> list[dict]:
    tokenized_query = tokenize(query)
    response = collection.query.bm25(
        query=tokenized_query,
        query_properties=["search_text"],
        limit=top_k,
        filters=filters,
        return_metadata=MetadataQuery(score=True),
    )
    return _format_doc_results(response.objects, "keyword")


def _hybrid_search_doc(collection, query, top_k, filters) -> list[dict]:
    try:
        query_vector = get_embedding(query)
    except Exception:
        logger.exception("生成查询向量失败，回退到关键字检索")
        return _keyword_search_doc(collection, query, top_k, filters)

    tokenized_query = tokenize(query)
    response = collection.query.hybrid(
        query=tokenized_query,
        vector=query_vector,
        alpha=0.5,
        limit=top_k,
        filters=filters,
        fusion_type=HybridFusion.RELATIVE_SCORE,
        query_properties=["search_text"],
        return_metadata=MetadataQuery(score=True),
    )
    return _format_doc_results(response.objects, "hybrid")


def _format_doc_results(objects, match_type: str) -> list[dict]:
    results: list[dict] = []
    for obj in objects:
        props = obj.properties
        score = 0.0
        if hasattr(obj.metadata, "distance") and obj.metadata.distance is not None:
            score = round(1 - obj.metadata.distance, 4)
        elif hasattr(obj.metadata, "score") and obj.metadata.score is not None:
            score = round(obj.metadata.score, 4)

        results.append({
            "type": "document_chunk",
            "document_id": str(props.get("document_id", "")),
            "kb_id": str(props.get("kb_id", "")),
            "chunk_index": props.get("chunk_index", 0),
            "content": props.get("content", ""),
            "title": props.get("title", ""),
            "file_type": props.get("file_type", ""),
            "score": score,
            "match_type": match_type,
        })
    return results
