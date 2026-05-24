import logging

import jieba

logger = logging.getLogger("myknowledge.tokenizer")


def tokenize(text: str) -> str:
    """对中文文本进行 jieba 分词，结果以空格连接，用于 Weaviate BM25 索引"""
    if not text:
        return ""
    tokens = jieba.lcut(text)
    return " ".join(t.strip() for t in tokens if t.strip())


def tokenize_qa(question: str, answer: str) -> tuple[str, str, str]:
    """对问答对的 question/answer 进行分词，返回 (tokenized_content, tokenized_question, tokenized_answer)"""
    tq = tokenize(question)
    ta = tokenize(answer)
    tc = f"{tq} {ta}"
    return tc, tq, ta
