from __future__ import annotations

import re
from typing import List

from math_mentor.agents.base import Agent
from math_mentor.models.schemas import StructuredProblem


class ParserAgent(Agent):
    name = "Parser Agent"

    TOPIC_KEYWORDS = {
        "probability": ["probability", "random", "dice", "coin", "arrange", "combination", "permutation"],
        "calculus": ["derivative", "differentiate", "limit", "max", "min", "optimization"],
        "linear_algebra": ["matrix", "vector", "determinant", "eigen"],
        "algebra": ["solve", "equation", "quadratic", "polynomial", "factor"],
    }

    def _infer_topic(self, text: str) -> str:
        t = text.lower()
        for topic, kws in self.TOPIC_KEYWORDS.items():
            if any(kw in t for kw in kws):
                return topic
        return "algebra"

    def _extract_variables(self, text: str) -> List[str]:
        vars_found = sorted(set(re.findall(r"\b[a-zA-Z]\b", text)))
        return [v for v in vars_found if v.lower() not in {"a", "i"}]

    def _extract_constraints(self, text: str) -> List[str]:
        return re.findall(r"[a-zA-Z]\s*(?:>=|<=|=|>|<)\s*[-+]?\d+", text)

    def run(self, raw_text: str) -> StructuredProblem:
        cleaned = " ".join(raw_text.replace("\n", " ").split())
        needs_clarification = len(cleaned) < 12 or "??" in cleaned or "maybe" in cleaned.lower()
        reason = "Input seems incomplete or ambiguous." if needs_clarification else None
        return StructuredProblem(
            problem_text=cleaned,
            topic=self._infer_topic(cleaned),
            variables=self._extract_variables(cleaned),
            constraints=self._extract_constraints(cleaned),
            needs_clarification=needs_clarification,
            clarification_reason=reason,
        )
