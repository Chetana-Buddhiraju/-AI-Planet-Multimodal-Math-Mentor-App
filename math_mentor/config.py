from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    memory_file: str = os.getenv("MEMORY_FILE", "data/memory/memory.jsonl")
    knowledge_dir: str = os.getenv("KNOWLEDGE_DIR", "data/knowledge")
    top_k: int = int(os.getenv("TOP_K", "4"))
