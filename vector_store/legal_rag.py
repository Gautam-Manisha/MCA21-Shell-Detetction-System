import json
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

CORPUS_PATH = Path(__file__).resolve().parent.parent / "data" / "legal_corpus" / "companies_act_clauses.json"


class LegalRAGIndex:
    """Simple, fast TF-IDF vector retriever over Companies Act, 2013 clauses."""

    def __init__(self, corpus_path: Path = CORPUS_PATH):
        with open(corpus_path, "r", encoding="utf-8") as f:
            self.clauses = json.load(f)

        documents = [
            f"{c['section']} {c['title']} {' '.join(c['tags'])} {c['summary']}"
            for c in self.clauses
        ]
        self.vectorizer = TfidfVectorizer(stop_words="english")
        self.matrix = self.vectorizer.fit_transform(documents)

    def search(self, query: str, top_k: int = 3) -> list[dict]:
        """Return top-k legal clauses ranked by cosine similarity."""
        if not query or not query.strip():
            return []

        q_vec = self.vectorizer.transform([query])
        scores = cosine_similarity(q_vec, self.matrix).flatten()
        ranked_indices = scores.argsort()[::-1][:top_k]

        results = []
        for idx in ranked_indices:
            score = float(scores[idx])
            if score > 0.0:
                results.append({
                    **self.clauses[idx],
                    "relevance_score": round(score, 3),
                })
        return results


_INDEX: LegalRAGIndex | None = None


def get_legal_index() -> LegalRAGIndex:
    global _INDEX
    if _INDEX is None:
        _INDEX = LegalRAGIndex()
    return _INDEX
