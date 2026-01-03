from typing import List

def sentence_chunk(
    sentences: List[str],
    max_sentences: int = 2,
    overlap: int = 1,
) -> List[str]:
    chunks = []
    i = 0

    while i < len(sentences):
        chunk = sentences[i : i + max_sentences]
        chunks.append(" ".join(chunk))
        i += max_sentences - overlap

    return chunks
