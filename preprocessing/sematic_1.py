import re
from typing import Optional

from preprocessing.base import base_normalize


def remove_urls(text: str) -> str:
    """
    Remove URLs which do not contribute to semantics.
    """
    return re.sub(r"http\S+|www\S+", "", text)


def remove_html_tags(text: str) -> str:
    """
    Remove basic HTML tags if present.
    """
    return re.sub(r"<[^>]+>", "", text)


def normalize_for_semantic(text: Optional[str]) -> str:
    """
    Semantic normalization for:
    - semantic search
    - embedding
    - paraphrase plagiarism detection

    MUST preserve:
    - punctuation
    - casing
    - sentence structure
    """
    if not text:
        return ""

    # 1. Base normalize (unicode, invisible chars, whitespace)
    text = base_normalize(text)

    # 2. Remove URLs (noise)
    text = remove_urls(text)

    # 3. Remove HTML tags (optional but safe)
    text = remove_html_tags(text)

    # 4. Normalize whitespace again (after removals)
    text = re.sub(r"\s+", " ", text).strip()

    return text
