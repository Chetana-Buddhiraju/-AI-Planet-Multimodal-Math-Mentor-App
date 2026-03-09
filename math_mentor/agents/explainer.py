from __future__ import annotations

from typing import List

from math_mentor.agents.base import Agent
from math_mentor.llm.client import LLMClient
from math_mentor.models.schemas import RetrievedChunk, StructuredProblem


class ExplainerAgent(Agent):
    name = "Explainer / Tutor Agent"

    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm

    def run(self, problem: StructuredProblem, solution_text: str, context: List[RetrievedChunk]) -> str:
        if self.llm.enabled:
            prompt = (
                "Turn this solution into a clear step-by-step explanation for a JEE student.\n"
                f"Problem: {problem.problem_text}\n"
                f"Draft solution: {solution_text}\n"
                "Keep it concise and educational."
            )
            out = self.llm.complete(prompt)
            if out.strip():
                return out.strip()

        sources = ", ".join(sorted({c.source for c in context})) if context else "no external source"
        return (
            "Step 1: Parse what is asked and list known constraints.\n"
            "Step 2: Select formula/template from retrieved context.\n"
            "Step 3: Apply algebra/calculus/probability operations carefully.\n"
            "Step 4: Check domain/edge conditions and finalize.\n\n"
            f"Draft result: {solution_text}\n"
            f"References used: {sources}"
        )
