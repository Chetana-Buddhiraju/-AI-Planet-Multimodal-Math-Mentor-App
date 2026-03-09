from __future__ import annotations

from dataclasses import dataclass
from typing import List

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from math_mentor.rag.knowledge_loader import KBChunk


@dataclass
class SearchResult:
    chunk: KBChunk
    score: float


class TfidfVectorStore:
    def __init__(self, chunks: List[KBChunk]) -> None:
        self.chunks = chunks
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
        corpus = [c.content for c in chunks] or [""]
        self.matrix = self.vectorizer.fit_transform(corpus)

    def search(self, query: str, top_k: int = 4) -> List[SearchResult]:
        if not self.chunks or not query.strip():
            return []
        qv = self.vectorizer.transform([query])
        sims = cosine_similarity(qv, self.matrix)[0]
        order = sims.argsort()[::-1][:top_k]
        results: List[SearchResult] = []
        for idx in order:
            score = float(sims[idx])
            if score <= 0:
                continue
            results.append(SearchResult(chunk=self.chunks[idx], score=score))
        return results
