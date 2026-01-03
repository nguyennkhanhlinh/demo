import unicodedata
import re
from typing import Optional


def normalize_unicode(text: str) -> str:
    """
    Normalize Unicode to NFC.
    Critical for Vietnamese text comparison.
    """
    return unicodedata.normalize("NFC", text)


def normalize_whitespace(text: str) -> str:
    """
    Collapse multiple whitespace into single space.
    """
    return re.sub(r"\s+", " ", text).strip()


def remove_invisible_chars(text: str) -> str:
    """
    Remove zero-width and invisible Unicode characters
    that often appear in copied text.
    """
    invisible_chars = [
        "\u200b",  # zero width space
        "\u200c",
        "\u200d",
        "\ufeff",  # BOM
    ]
    for ch in invisible_chars:
        text = text.replace(ch, "")
    return text


def base_normalize(text: Optional[str]) -> str:
    """
    Base normalization shared by:
    - plagiarism checking
    - full-text search
    - semantic search

    This function MUST NOT change semantics.
    """
    if not text:
        return ""

    text = normalize_unicode(text)
    text = remove_invisible_chars(text)
    text = normalize_whitespace(text)

    return text
