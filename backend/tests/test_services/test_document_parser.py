from app.services.document_parser import parse_file, _is_garbled


class TestIsGarbled:
    def test_empty_text(self):
        assert _is_garbled("") is True

    def test_whitespace_only(self):
        assert _is_garbled("   \n\t  ") is True

    def test_chinese_text(self):
        assert _is_garbled("这是一段中文文本") is False

    def test_english_text(self):
        assert _is_garbled("This is English text") is False

    def test_mixed_text(self):
        assert _is_garbled("中English混合text") is False

    def test_garbled_text(self):
        assert _is_garbled("���$$$%%%^^^") is True


class TestParseTxt:
    def test_read_content(self, tmp_path):
        file_path = tmp_path / "test.txt"
        file_path.write_text("Hello World\n你好世界", encoding="utf-8")
        result = parse_file(str(file_path), "txt")
        assert result == "Hello World\n你好世界"


class TestParseMd:
    def test_strip_syntax(self, tmp_path):
        file_path = tmp_path / "test.md"
        file_path.write_text(
            "# Title\n\nSome **bold** text\n\n- list item 1\n- list item 2\n\n```python\nprint('code')\n```\n\n[link text](http://example.com)",
            encoding="utf-8",
        )
        result = parse_file(str(file_path), "md")
        assert "Title" in result
        assert "bold" in result
        assert "list item 1" in result
        assert "list item 2" in result
        assert "print" not in result
        assert "link text" in result
        assert "http://example.com" not in result

    def test_code_blocks_removed(self, tmp_path):
        file_path = tmp_path / "test.md"
        file_path.write_text("```\ncode here\n```\n\nnormal text", encoding="utf-8")
        result = parse_file(str(file_path), "md")
        assert "normal text" in result
        assert "code here" not in result


class TestParseHtml:
    def test_extract_text(self, tmp_path):
        file_path = tmp_path / "test.html"
        file_path.write_text(
            "<html><body><h1>Title</h1><p>Paragraph</p><script>js code</script></body></html>",
            encoding="utf-8",
        )
        result = parse_file(str(file_path), "html")
        assert "Title" in result
        assert "Paragraph" in result
        assert "js code" not in result


class TestParseFileErrors:
    def test_unsupported_type(self, tmp_path):
        file_path = tmp_path / "test.xyz"
        file_path.write_text("content")
        try:
            parse_file(str(file_path), "xyz")
            assert False, "should have raised"
        except ValueError as e:
            assert "不支持的文件类型" in str(e)

    def test_parser_failure_returns_empty(self, tmp_path):
        file_path = tmp_path / "nonexistent.txt"
        result = parse_file(str(file_path), "txt")
        assert result == ""
