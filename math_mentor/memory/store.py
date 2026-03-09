from __future__ import annotations

import json
from pathlib import Path
from typing import List

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from math_mentor.models.schemas import MemoryRecord


class MemoryStore:
    def __init__(self, filepath: str) -> None:
        self.path = Path(filepath)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.path.write_text("", encoding="utf-8")

    def add(self, record: MemoryRecord) -> None:
        with self.path.open("a", encoding="utf-8") as f:
            f.write(record.model_dump_json() + "\n")

    def all_records(self) -> List[MemoryRecord]:
        rows = []
        for line in self.path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            rows.append(MemoryRecord.model_validate_json(line))
        return rows

    def similar_problems(self, query: str, top_k: int = 2) -> List[MemoryRecord]:
        records = self.all_records()
        if not records:
            return []
        corpus = [r.parsed_question.problem_text for r in records]
        vec = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
        mat = vec.fit_transform(corpus)
        qv = vec.transform([query])
        sims = cosine_similarity(qv, mat)[0]
        order = sims.argsort()[::-1][:top_k]
        return [records[i] for i in order if sims[i] > 0.2]
