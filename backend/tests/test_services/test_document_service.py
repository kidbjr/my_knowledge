import os
from unittest.mock import MagicMock

from app.services.document_service import (
    _get_extension,
    list_documents,
    get_document,
    get_document_or_404,
    delete_document,
    create_document,
)
from app.core.exceptions import NotFoundError
from tests.conftest import create_test_kb, create_test_document, create_test_chunk


class TestGetExtension:
    def test_normal(self):
        assert _get_extension("file.txt") == "txt"

    def test_multiple_dots(self):
        assert _get_extension("archive.tar.gz") == "gz"

    def test_uppercase(self):
        assert _get_extension("FILE.PDF") == "pdf"

    def test_no_extension(self):
        assert _get_extension("noext") == ""

    def test_none(self):
        assert _get_extension(None) == ""


class TestListDocuments:
    def test_empty(self, session):
        kb = create_test_kb(session)
        items, total = list_documents(session, kb.id)
        assert total == 0
        assert items == []

    def test_filter_by_kb(self, session):
        kb1 = create_test_kb(session)
        kb2 = create_test_kb(session)
        create_test_document(session, kb1.id)
        create_test_document(session, kb2.id)

        items, total = list_documents(session, kb1.id)
        assert total == 1

    def test_pagination(self, session):
        kb = create_test_kb(session)
        for i in range(5):
            create_test_document(session, kb.id, file_name=f"doc_{i}.txt")

        items, total = list_documents(session, kb.id, skip=1, limit=2)
        assert total == 5
        assert len(items) == 2


class TestGetDocument:
    def test_found(self, session):
        kb = create_test_kb(session)
        doc = create_test_document(session, kb.id)
        result = get_document(session, doc.id)
        assert result is not None
        assert result.id == doc.id

    def test_not_found(self, session):
        result = get_document(session, "nonexistent")
        assert result is None


class TestGetDocumentOr404:
    def test_raises_not_found(self, session):
        try:
            get_document_or_404(session, "nonexistent")
            assert False, "should have raised"
        except NotFoundError:
            pass

    def test_raises_kb_mismatch(self, session):
        kb1 = create_test_kb(session)
        kb2 = create_test_kb(session)
        doc = create_test_document(session, kb1.id)
        try:
            get_document_or_404(session, doc.id, kb_id=kb2.id)
            assert False, "should have raised"
        except NotFoundError:
            pass

    def test_returns_document(self, session):
        kb = create_test_kb(session)
        doc = create_test_document(session, kb.id)
        result = get_document_or_404(session, doc.id, kb_id=kb.id)
        assert result.id == doc.id


class TestDeleteDocument:
    def test_delete_removes_record(self, session, mocker):
        mocker.patch("app.services.document_service.delete_document_vectors")
        kb = create_test_kb(session)
        doc = create_test_document(session, kb.id, file_path=None)
        delete_document(session, doc)
        assert get_document(session, doc.id) is None

    def test_delete_cleans_file(self, session, tmp_path, mocker):
        mocker.patch("app.services.document_service.delete_document_vectors")
        file_path = tmp_path / "to_delete.txt"
        file_path.write_text("content")
        kb = create_test_kb(session)
        doc = create_test_document(session, kb.id, file_path=str(file_path))
        delete_document(session, doc)
        assert not os.path.exists(str(file_path))


class TestCreateDocument:
    def test_unsupported_type(self, session):
        kb = create_test_kb(session)
        mock_file = MagicMock()
        mock_file.filename = "test.xyz"
        try:
            create_document(session, kb.id, mock_file)
            assert False, "should have raised"
        except ValueError as e:
            assert "不支持的文件类型" in str(e)

    def test_create_txt_document(self, session, tmp_path, mocker):
        mocker.patch("app.services.document_service.index_document_chunks", return_value=[])
        mocker.patch("app.services.document_service._storage_dir", return_value=str(tmp_path))

        kb = create_test_kb(session)
        mock_file = MagicMock()
        mock_file.filename = "hello.txt"
        mock_file.file.read.return_value = b"Hello World"

        doc = create_document(session, kb.id, mock_file)
        assert doc.title == "hello"
        assert doc.file_type == "txt"
        assert doc.status == "ready"
        assert doc.file_size == 11

    def test_create_document_parse_error(self, session, tmp_path, mocker):
        mocker.patch("app.services.document_service.index_document_chunks")
        mocker.patch("app.services.document_service._storage_dir", return_value=str(tmp_path))
        mocker.patch("app.services.document_service.parse_file", side_effect=Exception("parse failed"))

        kb = create_test_kb(session)
        mock_file = MagicMock()
        mock_file.filename = "bad.pdf"
        mock_file.file.read.return_value = b"bad data"

        doc = create_document(session, kb.id, mock_file)
        assert doc.status == "error"
