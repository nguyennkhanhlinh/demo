import re
from typing import Optional

from preprocessing.base import base_normalize

# try:
#     from underthesea import word_tokenize
#     _HAS_UNDER_THE_SEA = True
# except ImportError:
#     _HAS_UNDER_THE_SEA = False

def remove_punctuation_keep_dot(text: str) -> str:
    """
    Remove punctuation but KEEP dot (.)
    Useful when sentence splitting is needed later.
    """
    return re.sub(r"[^\w\s\.]", " ", text)

def remove_urls(text: str) -> str:
    return re.sub(r"http\S+|www\S+", " ", text)

def normalize_for_fulltext(text: Optional[str]) -> str:
    if not text:
        return ""

    # 1. Base normalize (unicode, whitespace, invisible chars)
    text = base_normalize(text)

    # 2. Lowercase (important for full-text)
    text = text.lower()

    # 3. Remove URLs
    text = remove_urls(text)

    # 4. Remove punctuation but keep dot
    text = remove_punctuation_keep_dot(text)

    # 5. Normalize whitespace again
    text = re.sub(r"\s+", " ", text).strip()

    # 6. Vietnamese tokenization (CRITICAL)
    # if _HAS_UNDER_THE_SEA:
    #     text = word_tokenize(text, format="text")

    return text
