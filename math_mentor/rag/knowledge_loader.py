from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List


@dataclass
class KBChunk:
    chunk_id: str
    source: str
    content: str


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 80) -> List[str]:
    text = text.strip()
    if not text:
        return []
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end])
        if end == len(text):
            break
        start = max(0, end - overlap)
    return chunks


def load_knowledge_chunks(knowledge_dir: str) -> List[KBChunk]:
    root = Path(knowledge_dir)
    chunks: List[KBChunk] = []
    for path in sorted(root.glob("*.md")):
        content = path.read_text(encoding="utf-8")
        for idx, chunk in enumerate(chunk_text(content)):
            chunks.append(KBChunk(chunk_id=f"{path.stem}-{idx}", source=path.name, content=chunk))
    return chunks
