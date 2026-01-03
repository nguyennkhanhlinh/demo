from typing import List, Dict
from collections import defaultdict
import math

from preprocessing.full_text import normalize_for_fulltext


class FullTextSearch:
    def __init__(self, k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b
        self.documents: List[str] = []
        self.doc_lengths: Dict[int, int] = {}
        self.avg_doc_length: float = 0.0
        self.inverted_index: Dict[str, Dict[int, int]] = defaultdict(dict)
        self.df: Dict[str, int] = defaultdict(int)

    # Indexing
    def add_document(self, doc: str) -> int:
        doc_id = len(self.documents)
        self.documents.append(doc)

        tokens = normalize_for_fulltext(doc)
        if not tokens:
            self.doc_lengths[doc_id] = 0
            return doc_id

        self.doc_lengths[doc_id] = len(tokens)

        tf = defaultdict(int)
        for token in tokens:
            tf[token] += 1

        for term, freq in tf.items():
            self.inverted_index[term][doc_id] = freq
            self.df[term] += 1

        self._update_avg_doc_length()
        return doc_id

    def _update_avg_doc_length(self):
        valid_docs = [l for l in self.doc_lengths.values() if l > 0]
        self.avg_doc_length = (
            sum(valid_docs) / len(valid_docs) if valid_docs else 0.0
        )

    #
    def _idf(self, term: str) -> float:
        df = self.df.get(term, 0)
        N = len(self.documents)
        return math.log(1 + (N - df + 0.5) / (df + 0.5))


    # Search
    def search(self, query: str, top_k: int = 5):
        query_tokens = set(normalize_for_fulltext(query))  
        scores = defaultdict(float)

        for term in query_tokens:
            if term not in self.inverted_index:
                continue

            idf = self._idf(term)

            for doc_id, tf in self.inverted_index[term].items():
                dl = self.doc_lengths.get(doc_id, 0)
                if dl == 0:
                    continue

                denom = tf + self.k1 * (
                    1 - self.b + self.b * dl / self.avg_doc_length
                )
                score = idf * (tf * (self.k1 + 1)) / denom
                scores[doc_id] += score

        ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        return ranked[:top_k]

    def get_document(self, doc_id: int) -> str:
        return self.documents[doc_id]
    
    
# if __name__ == "__main__":
#     fts = FullTextSearch()

#     docs = [
#         "This is a document about artificial intelligence.",
#         "Artificial intelligence helps humans in many fields.",
#         "Machine learning",
#     ]

#     for d in docs:
#         fts.add_document(d)

#     results = fts.search("artificial intelligence")

#     for doc_id, score in results:
#         print(f"[{doc_id}] score={score:.4f}")
#         print(fts.get_document(doc_id))
