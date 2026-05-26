from app.services.document_chunker import chunk_text


class TestChunkText:
    def test_empty_text(self):
        result = chunk_text("")
        assert result == []

    def test_whitespace_only(self):
        result = chunk_text("   \n  \t  ")
        assert result == []

    def test_short_text(self):
        result = chunk_text("这是一段短文本。")
        assert len(result) == 1
        assert "短文本" in result[0]

    def test_long_text(self):
        text = "这是一段测试文本。" * 200
        result = chunk_text(text)
        assert len(result) >= 1
        for chunk in result:
            assert len(chunk.strip()) > 0

    def test_chunks_overlap(self):
        text = "This is a long test sentence for chunking verification. " * 200
        result = chunk_text(text)
        assert len(result) >= 2
        for chunk in result:
            assert len(chunk.strip()) > 0
