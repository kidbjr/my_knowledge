import logging
import uuid

import weaviate
from weaviate.collections.classes.grpc import HybridFusion, MetadataQuery

from app.embeddings import get_embedding
from app.models.qa_pair import QAPair
from app.services.document_index import search_document_chunks
from app.utils.tokenizer import tokenize
from app.weaviate import get_weaviate_client

logger = logging.getLogger("myknowledge.vector_index")

COLLECTION_NAME = "KBEntry"


def _get_collection():
    client = get_weaviate_client()
    return client.collections.get(COLLECTION_NAME)


def index_qa_pair(qa_pair: QAPair) -> str | None:
    """向量化问答对并写入 Weaviate，返回 Weaviate UUID 或 None"""
    try:
        # 原始文本用于 embedding
        original_text = f"{qa_pair.question}\n{qa_pair.answer}"
        vector = get_embedding(original_text)

        # 分词文本存入独立字段，专用于 BM25 关键字检索
        search_text = tokenize(original_text)
        entry_uuid = uuid.uuid4()

        collection = _get_collection()
        collection.data.insert(
            uuid=entry_uuid,
            properties={
                "kb_id": uuid.UUID(qa_pair.kb_id),
                "qa_pair_id": uuid.UUID(qa_pair.id),
                "type": "qa",
                "content": original_text,
                "question": qa_pair.question,
                "answer": qa_pair.answer,
                "search_text": search_text,
                "tags": qa_pair.tags or "",
                "category": qa_pair.category or "",
            },
            vector=vector,
        )
        weaviate_id = str(entry_uuid)
        logger.info(f"已索引问答对 {qa_pair.id} → Weaviate {weaviate_id}")
        return weaviate_id
    except Exception:
        logger.exception(f"索引问答对 {qa_pair.id} 失败")
        return None


def index_qa_pairs_batch(qa_pairs: list[QAPair]) -> list[str | None]:
    """批量向量化问答对并写入 Weaviate，返回 Weaviate UUID 列表"""
    if not qa_pairs:
        return []

    try:
        # 批量获取 embeddings
        texts = [f"{qa.question}\n{qa.answer}" for qa in qa_pairs]
        vectors = [get_embedding(t) for t in texts]
    except Exception:
        logger.exception("批量获取 embedding 失败")
        return [None] * len(qa_pairs)

    collection = _get_collection()
    results: list[str | None] = []
    uuids = [uuid.uuid4() for _ in qa_pairs]

    objects_to_insert: list[dict] = []
    for i, qa in enumerate(qa_pairs):
        search_text = tokenize(texts[i])
        entry_uuid = uuids[i]
        results.append(str(entry_uuid))
        objects_to_insert.append({
            "uuid": entry_uuid,
            "properties": {
                "kb_id": uuid.UUID(qa.kb_id),
                "qa_pair_id": uuid.UUID(qa.id),
                "type": "qa",
                "content": texts[i],
                "question": qa.question,
                "answer": qa.answer,
                "search_text": search_text,
                "tags": qa.tags or "",
                "category": qa.category or "",
            },
            "vector": vectors[i],
        })

    for obj in objects_to_insert:
        try:
            collection.data.insert(
                uuid=obj["uuid"],
                properties=obj["properties"],
                vector=obj["vector"],
            )
        except Exception:
            logger.exception(f"写入 QA 向量失败: {obj['properties']['qa_pair_id']}")
            results[-1] = None

    logger.info(f"索引 {len(qa_pairs)} 条问答对完成")

    return results


def delete_qa_vector(weaviate_uuid: str) -> bool:
    """从 Weaviate 删除指定向量"""
    try:
        collection = _get_collection()
        collection.data.delete_by_id(uuid.UUID(weaviate_uuid))
        logger.info(f"已从 Weaviate 删除 {weaviate_uuid}")
        return True
    except Exception:
        logger.exception(f"删除 Weaviate 向量 {weaviate_uuid} 失败")
        return False


def search_in_kb(
    kb_id: str,
    query: str,
    mode: str = "hybrid",
    top_k: int = 10,
) -> list[dict]:
    """在指定知识库内检索（QA + 文档块统一返回）"""
    # QA search
    collection = _get_collection()
    kb_filter = weaviate.classes.query.Filter.by_property("kb_id").equal(uuid.UUID(kb_id))

    if mode == "keyword":
        qa_results = _keyword_search(collection, query, top_k, kb_filter)
    elif mode == "semantic":
        qa_results = _semantic_search(collection, query, top_k, kb_filter)
    else:
        qa_results = _hybrid_search(collection, query, top_k, kb_filter)

    # Document chunk search
    try:
        doc_results = search_document_chunks(kb_id, query, mode=mode, top_k=top_k)
    except Exception:
        logger.warning("DocumentChunk 搜索失败，仅返回 QA 结果")
        doc_results = []

    return _merge_results(qa_results, doc_results, top_k)


def search_all(
    query: str,
    kb_ids: list[str] | None = None,
    mode: str = "hybrid",
    top_k: int = 10,
) -> list[dict]:
    """跨知识库检索（QA + 文档块统一返回）"""
    # QA search
    collection = _get_collection()

    filters = None
    if kb_ids:
        kb_uuids = [uuid.UUID(kid) for kid in kb_ids]
        filters = weaviate.classes.query.Filter.by_property("kb_id").contains_any(kb_uuids)

    if mode == "keyword":
        qa_results = _keyword_search(collection, query, top_k, filters)
    elif mode == "semantic":
        qa_results = _semantic_search(collection, query, top_k, filters)
    else:
        qa_results = _hybrid_search(collection, query, top_k, filters)

    # Document chunk search
    try:
        doc_results = _search_document_chunks_global(query, kb_ids, mode, top_k)
    except Exception:
        logger.warning("DocumentChunk 全局搜索失败，仅返回 QA 结果")
        doc_results = []

    return _merge_results(qa_results, doc_results, top_k)


def _search_document_chunks_global(
    query: str,
    kb_ids: list[str] | None,
    mode: str,
    top_k: int,
) -> list[dict]:
    """跨知识库搜索文档块。如果指定了 kb_ids，逐个知识库搜索再合并。"""
    if kb_ids:
        all_results: list[dict] = []
        for kid in kb_ids:
            try:
                all_results.extend(search_document_chunks(kid, query, mode=mode, top_k=top_k))
            except Exception:
                pass
        return all_results
    else:
        # Search across all KBs — use the DocumentChunk collection without kb_id filter
        from app.weaviate import get_weaviate_client
        from weaviate.collections.classes.grpc import HybridFusion, MetadataQuery

        client = get_weaviate_client()
        try:
            doc_collection = client.collections.get("DocumentChunk")
        except Exception:
            return []

        if mode == "keyword":
            tokenized_query = tokenize(query)
            response = doc_collection.query.bm25(
                query=tokenized_query,
                query_properties=["search_text"],
                limit=top_k,
                return_metadata=MetadataQuery(score=True),
            )
            return _format_doc_results(response.objects, "keyword")
        elif mode == "semantic":
            try:
                query_vector = get_embedding(query)
            except Exception:
                return []
            response = doc_collection.query.near_vector(
                near_vector=query_vector,
                limit=top_k,
                return_metadata=MetadataQuery(distance=True),
            )
            return _format_doc_results(response.objects, "semantic")
        else:
            try:
                query_vector = get_embedding(query)
            except Exception:
                return []
            tokenized_query = tokenize(query)
            response = doc_collection.query.hybrid(
                query=tokenized_query,
                vector=query_vector,
                alpha=0.5,
                limit=top_k,
                fusion_type=HybridFusion.RELATIVE_SCORE,
                query_properties=["search_text"],
                return_metadata=MetadataQuery(score=True),
            )
            return _format_doc_results(response.objects, "hybrid")


def _format_doc_results(objects, match_type: str) -> list[dict]:
    """Format DocumentChunk search results with unified fields."""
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
            "title": props.get("title", ""),
            "chunk_index": props.get("chunk_index", 0),
            "content": props.get("content", ""),
            "score": score,
            "match_type": match_type,
        })
    return results


def _merge_results(qa_results: list[dict], doc_results: list[dict], top_k: int) -> list[dict]:
    """Merge QA and document chunk results, sorted by score descending."""
    # Add type marker to QA results
    for r in qa_results:
        r["type"] = "qa"
    for r in doc_results:
        r["type"] = "document_chunk"

    all_results = qa_results + doc_results
    all_results.sort(key=lambda r: r.get("score", 0), reverse=True)
    return all_results[:top_k]


def _semantic_search(
    collection,
    query: str,
    top_k: int,
    filters,
) -> list[dict]:
    """语义检索：先生成查询向量，再 nearVector 搜索"""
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
    return _format_results(response.objects, "semantic")


def _keyword_search(
    collection,
    query: str,
    top_k: int,
    filters,
) -> list[dict]:
    """关键字检索：BM25（查询词经 jieba 分词后检索 search_text 字段）"""
    tokenized_query = tokenize(query)
    response = collection.query.bm25(
        query=tokenized_query,
        query_properties=["search_text"],
        limit=top_k,
        filters=filters,
        return_metadata=MetadataQuery(score=True),
    )
    return _format_results(response.objects, "keyword")


def _hybrid_search(
    collection,
    query: str,
    top_k: int,
    filters,
) -> list[dict]:
    """混合检索：语义 + 关键字融合（关键字部分经 jieba 分词检索 search_text）"""
    try:
        query_vector = get_embedding(query)
    except Exception:
        logger.exception("生成查询向量失败，回退到关键字检索")
        return _keyword_search(collection, query, top_k, filters)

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
    return _format_results(response.objects, "hybrid")


def _format_results(objects, match_type: str) -> list[dict]:
    results: list[dict] = []
    for obj in objects:
        props = obj.properties
        score = 0.0
        if hasattr(obj.metadata, "distance") and obj.metadata.distance is not None:
            score = round(1 - obj.metadata.distance, 4)
        elif hasattr(obj.metadata, "score") and obj.metadata.score is not None:
            score = round(obj.metadata.score, 4)

        results.append({
            "qa_pair_id": str(props.get("qa_pair_id", "")),
            "kb_id": str(props.get("kb_id", "")),
            "question": props.get("question", ""),
            "answer": props.get("answer", ""),
            "tags": props.get("tags") or None,
            "category": props.get("category") or None,
            "score": score,
            "match_type": match_type,
        })
    return results
