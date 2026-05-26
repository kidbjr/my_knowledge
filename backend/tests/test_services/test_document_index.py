import uuid
from unittest.mock import MagicMock

from app.services.document_index import (
    _format_doc_results,
    index_document_chunks,
    delete_document_vectors,
    search_document_chunks,
)


class FakeObj:
    def __init__(self, properties, metadata):
        self.properties = properties
        self.metadata = metadata


class FakeMetadata:
    def __init__(self, distance=None, score=None):
        self.distance = distance
        self.score = score


class TestFormatDocResults:
    def test_empty(self):
        assert _format_doc_results([], "semantic") == []

    def test_format_semantic(self):
        obj = FakeObj(
            properties={"document_id": uuid.uuid4(), "kb_id": uuid.uuid4(), "chunk_index": 0, "content": "text", "title": "T", "file_type": "txt"},
            metadata=FakeMetadata(distance=0.2),
        )
        results = _format_doc_results([obj], "semantic")
        assert len(results) == 1
        assert results[0]["type"] == "document_chunk"
        assert results[0]["score"] == round(1 - 0.2, 4)
        assert results[0]["match_type"] == "semantic"

    def test_format_keyword(self):
        obj = FakeObj(
            properties={"document_id": uuid.uuid4(), "kb_id": uuid.uuid4(), "chunk_index": 1, "content": "text2", "title": "T2", "file_type": "md"},
            metadata=FakeMetadata(score=0.85),
        )
        results = _format_doc_results([obj], "keyword")
        assert len(results) == 1
        assert results[0]["score"] == 0.85

    def test_format_no_metadata(self):
        obj = FakeObj(
            properties={"document_id": uuid.uuid4(), "kb_id": uuid.uuid4(), "chunk_index": 0, "content": "", "title": "", "file_type": ""},
            metadata=FakeMetadata(),
        )
        results = _format_doc_results([obj], "hybrid")
        assert results[0]["score"] == 0.0


class TestDeleteDocumentVectors:
    def test_delete_non_existent(self, mocker):
        mock_collection = MagicMock()
        mocker.patch("app.services.document_index._get_doc_collection", return_value=mock_collection)
        result = delete_document_vectors(str(uuid.uuid4()))
        assert result is True


class TestIndexDocumentChunks:
    def test_empty_chunks(self, session):
        from tests.conftest import create_test_kb, create_test_document
        kb = create_test_kb(session, id=str(uuid.uuid4()))
        doc = create_test_document(session, kb.id)
        result = index_document_chunks([], doc)
        assert result == []


class TestSearchDocumentChunks:
    def test_semantic_mode(self, session, mocker):
        from tests.conftest import create_test_kb
        kb = create_test_kb(session, id=str(uuid.uuid4()))
        mock_collection = MagicMock()
        mock_response = MagicMock()
        mock_response.objects = []
        mock_collection.query.near_vector.return_value = mock_response
        mocker.patch("app.services.document_index._get_doc_collection", return_value=mock_collection)

        results = search_document_chunks(kb.id, "测试查询", mode="semantic")
        assert results == []

    def test_keyword_mode(self, session, mocker):
        from tests.conftest import create_test_kb
        kb = create_test_kb(session, id=str(uuid.uuid4()))
        mock_collection = MagicMock()
        mock_response = MagicMock()
        mock_response.objects = []
        mock_collection.query.bm25.return_value = mock_response
        mocker.patch("app.services.document_index._get_doc_collection", return_value=mock_collection)

        results = search_document_chunks(kb.id, "测试查询", mode="keyword")
        assert results == []

    def test_hybrid_mode(self, session, mocker):
        from tests.conftest import create_test_kb
        kb = create_test_kb(session, id=str(uuid.uuid4()))
        mock_collection = MagicMock()
        mock_response = MagicMock()
        mock_response.objects = []
        mock_collection.query.hybrid.return_value = mock_response
        mocker.patch("app.services.document_index._get_doc_collection", return_value=mock_collection)

        results = search_document_chunks(kb.id, "测试查询")
        assert results == []
