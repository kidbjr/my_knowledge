import uuid
from unittest.mock import MagicMock

from app.services.vector_index import (
    _format_results,
    delete_qa_vector,
    index_qa_pair,
    index_qa_pairs_batch,
)


class TestFormatResults:
    def test_empty(self):
        assert _format_results([], "semantic") == []

    def test_format_semantic(self):
        obj = MagicMock()
        obj.properties = {"qa_pair_id": uuid.uuid4(), "kb_id": uuid.uuid4(),
                          "question": "Q?", "answer": "A.", "tags": "t", "category": "c"}
        obj.metadata.distance = 0.25
        obj.metadata.score = None
        results = _format_results([obj], "semantic")
        assert len(results) == 1
        assert results[0]["match_type"] == "semantic"
        assert results[0]["score"] == 0.75  # 1 - 0.25

    def test_format_keyword(self):
        obj = MagicMock()
        obj.properties = {"qa_pair_id": uuid.uuid4(), "kb_id": uuid.uuid4(),
                          "question": "", "answer": "", "tags": None, "category": None}
        obj.metadata.distance = None
        obj.metadata.score = 0.92
        results = _format_results([obj], "keyword")
        assert results[0]["score"] == 0.92
        assert results[0]["tags"] is None

    def test_format_no_metadata(self):
        obj = MagicMock()
        obj.properties = {"qa_pair_id": uuid.uuid4(), "kb_id": uuid.uuid4(),
                          "question": "", "answer": ""}
        obj.metadata.distance = None
        obj.metadata.score = None
        results = _format_results([obj], "hybrid")
        assert results[0]["score"] == 0.0


class TestDeleteQAVector:
    def test_delete_non_existent(self):
        assert delete_qa_vector(str(uuid.uuid4())) is True


class TestIndexQAPair:
    def test_index_returns_uuid(self):
        """With mock Weaviate, index_qa_pair returns a UUID string."""
        from app.models.qa_pair import QAPair
        qa = QAPair(id=str(uuid.uuid4()), kb_id=str(uuid.uuid4()),
                     question="?", answer="!")
        result = index_qa_pair(qa)
        assert result is not None
        uuid.UUID(result)  # valid UUID

    def test_index_qa_pairs_batch_empty(self):
        assert index_qa_pairs_batch([]) == []
