from hybrid.full_text_search import FullTextSearch
from hybrid.sematic_search import SemanticSearch
from typing import List, Dict
from prompt import EXPLAIN_SYSTEM_PROMPT
from openai import OpenAI


class HybridPlagiarismChecker:
    def __init__(self):
        self.full_text_search = FullTextSearch()
        self.semantic_search = SemanticSearch()
        self.documents: List[str] = []

        self.FT_WEIGHT = 0.4
        self.SEM_WEIGHT = 0.6

    def add_document(self, doc: str) -> int:
        doc_id = self.full_text_search.add_document(doc)
        self.semantic_search.add_document(doc)
        self.documents.append(doc)
        return doc_id

    def load_documents_from_file(self, file_path: str):
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        paragraphs = content.split('\n\n')
        for para in paragraphs:
            if para.strip():
                self.add_document(para.strip())

    @staticmethod
    def _min_max_normalize(scores: Dict[int, float]) -> Dict[int, float]:
        if not scores:
            return {}

        min_s = min(scores.values())
        max_s = max(scores.values())

        if min_s == max_s:
            return {k: 1.0 for k in scores}

        return {
            k: (v - min_s) / (max_s - min_s)
            for k, v in scores.items()
        }

    def check_plagiarism(
        self,
        query: str,
        top_k: int = 5,
        threshold: float = 0.6
    ) -> dict:
        """
        Returns:
        {
            is_plagiarism: bool,
            label: str,
            results: [(doc_id, final_score)]
        }
        """

        # 1. Retrieve
        ft_results = self.full_text_search.search(query, top_k=top_k)
        sem_results = self.semantic_search.search(query, top_k=top_k)

        ft_scores = {doc_id: score for doc_id, score in ft_results}
        sem_scores = {doc_id: score for doc_id, score in sem_results}

        # 2. Normalize separately
        ft_norm = self._min_max_normalize(ft_scores)
        sem_norm = self._min_max_normalize(sem_scores)

        # 3. Combine
        all_doc_ids = set(ft_norm) | set(sem_norm)
        combined_raw = {}

        for doc_id in all_doc_ids:
            combined_raw[doc_id] = (
                self.FT_WEIGHT * ft_norm.get(doc_id, 0.0)
                + self.SEM_WEIGHT * sem_norm.get(doc_id, 0.0)
            )

        # 4. Normalize final score
        final_scores = self._min_max_normalize(combined_raw)

        ranked = sorted(
            final_scores.items(),
            key=lambda x: x[1],
            reverse=True
        )[:top_k]

        max_score = ranked[0][1] if ranked else 0.0

        # 5. Label
        if max_score < 0.3:
            label = "Clean"
        elif max_score < threshold:
            label = "Possible plagiarism"
        else:
            label = "Plagiarism detected"

        return {
            "is_plagiarism": max_score >= threshold,
            "label": label,
            "results": ranked
        }

    def get_document(self, doc_id: int) -> str:
        return self.documents[doc_id]
    
    def build_user_prompt(
        self,
        query: str,
        ranked_results: list,
        max_docs: int = 3
    ) -> str:
        references = []

        for doc_id, score in ranked_results[:max_docs]:
            references.append(
                f"""
        Document ID: {doc_id}
        Combined similarity score: {score:.4f}
        Content:
        {self.get_document(doc_id)}
        """
                )

            return f"""
        QUERY TEXT:
        {query}

        REFERENCE DOCUMENTS (TOP {max_docs} AFTER HYBRID RETRIEVAL):
        {''.join(references)}
        """

    def explain_with_ai(
        self,
        query: str,
        ranked_results: list,
        client,
        max_docs: int = 3
    ) -> str:
        """
        AI chỉ giải thích vì sao các đoạn này giống nhau
        """

        user_prompt = self.build_user_prompt(
            query=query,
            ranked_results=ranked_results,
            max_docs=max_docs
        )

        prompt = EXPLAIN_SYSTEM_PROMPT + "\n" + f"""
    .

    {user_prompt}
    """

        response = client.chat.completions.create(
            model="tngtech/deepseek-r1t2-chimera:free",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.0,
            max_tokens=1000,
        )

        return response.choices[0].message.content.strip()



if __name__ == "__main__":
    checker = HybridPlagiarismChecker()

    # Load documents
    checker.load_documents_from_file('data/document.txt')

    # Check plagiarism for a query
    query = "The latest trends point to a continuing AI renaissance. Multimodal models that can take multiple types of data as input are providing richer, more robust experiences. These models bring together computer vision image recognition and NLP speech recognition capabilities. Smaller models are also making strides in an age of diminishing returns with massive models with large parameter counts."
    result = checker.check_plagiarism(query, top_k=3, threshold=0.5)

    print(f"Plagiarism check for: '{query}'")
    print(f"Is plagiarism detected: {result['is_plagiarism']}")
    for doc_id, score in result['results']:
        print(f"Document {doc_id}: Combined score: {score:.4f}")
        print(f"  Content: {checker.get_document(doc_id)[:100]}...")
        print()

    top_score = result["results"][0][1]

    if top_score >= 0.8:
        verdict = "PLAGIARISM"
    elif top_score >= 0.6:
        verdict = "POSSIBLE"
    else:
        verdict = "CLEAN"

    print("VERDICT:", verdict)

    client = OpenAI(
        api_key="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",
        base_url="https://openrouter.ai/api/v1"
)

    explanation = checker.explain_with_ai(
        query=query,
        ranked_results=result["results"],
        client=client
)
    print("\nAI EXPLANATION:\n", explanation)
