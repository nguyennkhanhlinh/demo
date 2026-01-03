from typing import List, Tuple
import numpy as np
import faiss
from preprocessing.chunk.sentences_chunk import sentence_chunk
from sentence_transformers import SentenceTransformer
from preprocessing.sematic_1 import normalize_for_semantic
from collections import defaultdict

class SemanticSearch:
    def __init__(
        self,
        model_name: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
        dim: int = 384,  
    ):
        self.model = SentenceTransformer(model_name)

        self.raw_documents: List[str] = []
        self.chunks: List[str] = []
        self.chunk_to_doc: List[int] = []

        # ===== FAISS =====
        self.dim = dim
        self.index = faiss.IndexFlatIP(dim) 
    

    # INDEXING
    def add_document(self, doc: str) -> int:
        doc_id = len(self.raw_documents)
        self.raw_documents.append(doc)

        chunks = sentence_chunk(doc)
        if not chunks:
            return doc_id

        texts = [normalize_for_semantic(c) for c in chunks]
        embeddings = self.model.encode(
            texts,
            batch_size=32,
            convert_to_numpy=True,
            normalize_embeddings=True,
        )

        self.index.add(embeddings)

        for chunk in chunks:
            self.chunks.append(chunk)
            self.chunk_to_doc.append(doc_id)

        return doc_id

    # SEARCH 
    def search(self, query: str, top_k: int = 5) -> List[Tuple[int, float]]:
        if self.index.ntotal == 0:
            return []

        q_emb = self.model.encode(
            [normalize_for_semantic(query)],
            convert_to_numpy=True,
            normalize_embeddings=True,
        )

        D, I = self.index.search(q_emb, top_k * 10)

        doc_scores = defaultdict(list)

        for score, chunk_idx in zip(D[0], I[0]):
            doc_id = self.chunk_to_doc[chunk_idx]
            doc_scores[doc_id].append(float(score))

        results = []
        for doc_id, scores in doc_scores.items():
            top_scores = sorted(scores, reverse=True)[:3]
            final_score = float(np.mean(top_scores))
            results.append((doc_id, final_score))

        results.sort(key=lambda x: x[1], reverse=True)
        return results[:top_k]

    def get_document(self, doc_id: int) -> str:
        return self.raw_documents[doc_id]

    def get_chunks_of_document(self, doc_id: int) -> List[str]:
        return [
            c for c, d in zip(self.chunks, self.chunk_to_doc) if d == doc_id
        ]
