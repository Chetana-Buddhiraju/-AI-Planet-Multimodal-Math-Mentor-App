from __future__ import annotations

from typing import Optional
from openai import OpenAI


class LLMClient:
    def __init__(self, api_key: str, model: str) -> None:
        self.model = model
        self.client: Optional[OpenAI] = OpenAI(api_key=api_key) if api_key else None

    @property
    def enabled(self) -> bool:
        return self.client is not None

    def complete(self, prompt: str, system: str = "You are a precise math mentor assistant.") -> str:
        if not self.client:
            return ""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
        )
        return response.choices[0].message.content or ""
