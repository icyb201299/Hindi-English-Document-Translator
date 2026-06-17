from __future__ import annotations

from pathlib import Path
from typing import BinaryIO

from docx import Document


def extract_text(file: BinaryIO, filename: str) -> str:
    """Extract readable text from a supported uploaded file."""
    suffix = Path(filename).suffix.lower()

    if suffix == ".txt":
        return _extract_txt(file)
    if suffix == ".docx":
        return _extract_docx(file)
    if suffix == ".pdf":
        return _extract_pdf(file)

    raise ValueError("Unsupported file type. Please upload a .pdf, .docx, or .txt file.")


def _extract_txt(file: BinaryIO) -> str:
    data = file.read()
    if isinstance(data, str):
        return data
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return data.decode("utf-8", errors="replace")


def _extract_docx(file: BinaryIO) -> str:
    document = Document(file)
    paragraphs = [paragraph.text for paragraph in document.paragraphs if paragraph.text.strip()]
    return "\n\n".join(paragraphs)


def _extract_pdf(file: BinaryIO) -> str:
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise RuntimeError(
            "PDF support requires the pypdf package. Install dependencies from requirements.txt."
        ) from exc

    reader = PdfReader(file)
    pages = [(page.extract_text() or "").strip() for page in reader.pages]
    return "\n\n".join(page for page in pages if page)
