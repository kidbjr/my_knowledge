from app.utils.tokenizer import tokenize, tokenize_qa


def test_tokenize_empty():
    assert tokenize("") == ""


def test_tokenize_chinese():
    result = tokenize("如何部署到生产环境")
    assert "部署" in result
    assert "生产" in result
    assert " " in result  # space-separated


def test_tokenize_english():
    result = tokenize("hello world")
    assert "hello" in result
    assert "world" in result


def test_tokenize_qa():
    tc, tq, ta = tokenize_qa("如何部署", "使用Docker部署")
    assert "部署" in tq
    assert "部署" in ta
    assert tc == f"{tq} {ta}"
