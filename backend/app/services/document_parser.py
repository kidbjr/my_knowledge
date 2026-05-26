import io
import logging

logger = logging.getLogger("myknowledge.document_parser")


def parse_file(file_path: str, file_type: str) -> str:
    """Extract plain text from a document file. Returns empty string on failure."""
    parsers = {
        "pdf": _parse_pdf,
        "txt": _parse_txt,
        "md": _parse_md,
        "docx": _parse_docx,
        "html": _parse_html,
    }
    parser = parsers.get(file_type)
    if parser is None:
        raise ValueError(f"不支持的文件类型: {file_type}")
    try:
        return parser(file_path)
    except Exception:
        logger.exception(f"解析文件失败: {file_path}")
        return ""


def _parse_txt(file_path: str) -> str:
    with open(file_path, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def _parse_md(file_path: str) -> str:
    """Strip common markdown syntax to get readable plain text."""
    import re

    with open(file_path, "r", encoding="utf-8", errors="replace") as f:
        text = f.read()

    # Remove code blocks
    text = re.sub(r"```[\s\S]*?```", " ", text)
    # Remove inline code
    text = re.sub(r"`[^`]+`", " ", text)
    # Remove images
    text = re.sub(r"!\[.*?\]\(.*?\)", " ", text)
    # Remove links, keep text
    text = re.sub(r"\[([^\]]*)\]\(.*?\)", r"\1", text)
    # Remove header markers
    text = re.sub(r"^#{1,6}\s+", "", text, flags=re.MULTILINE)
    # Remove list markers
    text = re.sub(r"^[\s]*[-*+]\s+", "", text, flags=re.MULTILINE)
    # Remove bold/italic
    text = re.sub(r"\*{1,3}([^*]+)\*{1,3}", r"\1", text)
    # Remove horizontal rules
    text = re.sub(r"^[-*_]{3,}\s*$", "", text, flags=re.MULTILINE)
    # Remove blockquote markers
    text = re.sub(r"^>\s+", "", text, flags=re.MULTILINE)
    # Collapse whitespace
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _parse_pdf(file_path: str) -> str:
    from pypdf import PdfReader

    reader = PdfReader(file_path)
    parts: list[str] = []

    for page in reader.pages:
        text = ""
        # Try layout mode first (better for structured PDFs), fall back to plain
        for mode in ["layout", "plain"]:
            try:
                text = page.extract_text(extraction_mode=mode)
                if text and text.strip():
                    break
            except Exception:
                continue
        if text and text.strip():
            parts.append(text)

    result = "\n".join(parts)
    if _is_garbled(result):
        logger.warning(
            "PDF 提取的文本疑似乱码（有效字符占比过低），该 PDF 可能为扫描件或使用了不兼容的字体编码"
        )
        raise ValueError("PDF 文本提取质量过低，可能是扫描件或字体编码不兼容")
    return result


def _is_garbled(text: str, threshold: float = 0.15) -> bool:
    """Check if extracted text looks like garbled content.

    Returns True when the ratio of meaningful characters (Chinese, letters, digits)
    to total non-whitespace characters is below the threshold.
    """
    import re

    stripped = re.sub(r"\s+", "", text)
    if not stripped:
        return True

    meaningful = len(re.findall(r"[一-鿿\w]", stripped))
    return meaningful / len(stripped) < threshold


def _parse_docx(file_path: str) -> str:
    from docx import Document as DocxDocument

    doc = DocxDocument(file_path)
    parts: list[str] = []
    for para in doc.paragraphs:
        if para.text.strip():
            parts.append(para.text)
    return "\n".join(parts)


def _parse_html(file_path: str) -> str:
    from bs4 import BeautifulSoup

    with open(file_path, "r", encoding="utf-8", errors="replace") as f:
        soup = BeautifulSoup(f.read(), "html.parser")
    # Remove script and style elements
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()
    return soup.get_text(separator="\n", strip=True)
