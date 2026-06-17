from __future__ import annotations

from functools import lru_cache
from typing import Literal


Direction = Literal["en-hi", "hi-en"]

MODEL_NAMES: dict[Direction, str] = {
    "en-hi": "Helsinki-NLP/opus-mt-en-hi",
    "hi-en": "Helsinki-NLP/opus-mt-hi-en",
}


def get_model_name(direction: str) -> str:
    try:
        return MODEL_NAMES[direction]  # type: ignore[index]
    except KeyError as exc:
        raise ValueError("Unsupported translation direction. Use 'en-hi' or 'hi-en'.") from exc


def chunk_text(text: str, max_chars: int = 900) -> list[str]:
    """Split text into ordered chunks small enough for local translation models."""
    chunks: list[str] = []
    for paragraph in text.splitlines():
        paragraph = paragraph.strip()
        if not paragraph:
            continue
        chunks.extend(_chunk_paragraph(paragraph, max_chars))
    return chunks


def translate_text(text: str, direction: Direction) -> str:
    if not text.strip():
        return ""

    translator = get_translator(direction)
    translated_paragraphs: list[str] = []
    for paragraph in _non_empty_paragraphs(text):
        translated_chunks = [
            _extract_translation(translator(chunk, max_length=512))
            for chunk in _chunk_paragraph(paragraph, max_chars=900)
        ]
        translated_paragraphs.append(" ".join(translated_chunks))
    return "\n\n".join(translated_paragraphs)


@lru_cache(maxsize=2)
def get_translator(direction: Direction):
    try:
        from transformers import pipeline
    except ImportError as exc:
        raise RuntimeError(
            "Translation requires transformers, torch, sentencepiece, and sacremoses. "
            "Install dependencies from requirements.txt."
        ) from exc

    return pipeline("translation", model=get_model_name(direction))


def _non_empty_paragraphs(text: str) -> list[str]:
    paragraphs = [paragraph.strip() for paragraph in text.split("\n\n")]
    return [paragraph for paragraph in paragraphs if paragraph]


def _chunk_paragraph(paragraph: str, max_chars: int) -> list[str]:
    if max_chars < 1:
        raise ValueError("max_chars must be at least 1.")

    words = paragraph.split()
    chunks: list[str] = []
    current: list[str] = []
    current_len = 0

    for word in words:
        extra_space = 1 if current else 0
        if current and current_len + extra_space + len(word) > max_chars:
            chunks.append(" ".join(current))
            current = [word]
            current_len = len(word)
        else:
            current.append(word)
            current_len += extra_space + len(word)

    if current:
        chunks.append(" ".join(current))
    return chunks


def _extract_translation(result) -> str:
    if isinstance(result, list) and result and "translation_text" in result[0]:
        return str(result[0]["translation_text"]).strip()
    raise RuntimeError("Unexpected translation model response.")
