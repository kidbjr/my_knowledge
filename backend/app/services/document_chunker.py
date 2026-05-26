import logging

from llama_index.core import Document
from llama_index.core.node_parser import SentenceSplitter

logger = logging.getLogger("myknowledge.document_chunker")

_splitter = SentenceSplitter(
    chunk_size=512,
    chunk_overlap=50,
    paragraph_separator="\n\n",
    secondary_chunking_regex="[。！？.!?\n]",
)


def chunk_text(text: str) -> list[str]:
    """Split text into chunks suitable for embedding and retrieval."""
    if not text or not text.strip():
        return []

    try:
        doc = Document(text=text)
        nodes = _splitter.get_nodes_from_documents([doc])
        chunks = [n.get_content() for n in nodes if n.get_content().strip()]
        logger.info(f"文本分块完成: {len(chunks)} 块")
        return chunks
    except Exception:
        logger.exception("文本分块失败")
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        return paragraphs
