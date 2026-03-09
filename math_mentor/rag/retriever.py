from __future__ import annotations

from typing import List

from math_mentor.models.schemas import RetrievedChunk
from math_mentor.rag.knowledge_loader import load_knowledge_chunks
from math_mentor.rag.vector_store import TfidfVectorStore


class Retriever:
    def __init__(self, knowledge_dir: str, top_k: int) -> None:
        self.top_k = top_k
        chunks = load_knowledge_chunks(knowledge_dir)
        self.store = TfidfVectorStore(chunks)

    def retrieve(self, query: str) -> List[RetrievedChunk]:
        results = self.store.search(query, top_k=self.top_k)
        return [
            RetrievedChunk(
                chunk_id=r.chunk.chunk_id,
                source=r.chunk.source,
                content=r.chunk.content,
                score=r.score,
            )
            for r in results
        ]
