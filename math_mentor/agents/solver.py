from __future__ import annotations

import re
from typing import List

from math_mentor.agents.base import Agent
from math_mentor.llm.client import LLMClient
from math_mentor.models.schemas import RetrievedChunk, StructuredProblem
from math_mentor.utils.math_tools import safe_eval, UnsafeExpressionError


class SolverAgent(Agent):
    name = "Solver Agent"

    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm

    def _try_eval_expression(self, text: str) -> str:
        compact = text.lower().replace("^", "**")
        match = re.search(r"(?:evaluate|compute|find)\s*[:]?\s*([0-9\s\+\-\*\/\(\)\.\*]{3,})", compact)
        expr = match.group(1).strip() if match else ""
        if not expr:
            return ""
        try:
            value = safe_eval(expr)
            return f"Computed value: {value}"
        except UnsafeExpressionError:
            return ""
        except Exception:
            return ""

    def run(self, problem: StructuredProblem, strategy: str, context: List[RetrievedChunk], memory_hints: List[str]) -> str:
        context_block = "\n\n".join(f"[{c.source}] {c.content[:300]}" for c in context)
        hints = "\n".join(memory_hints)

        if self.llm.enabled:
            prompt = (
                "Solve the JEE-style math problem carefully.\n"
                f"Problem: {problem.problem_text}\n"
                f"Topic: {problem.topic}\n"
                f"Constraints: {problem.constraints}\n"
                f"Strategy: {strategy}\n"
                f"Retrieved context: {context_block or 'None'}\n"
                f"Memory hints: {hints or 'None'}\n"
                "Return:\n"
                "1) final answer\n"
                "2) concise reasoning"
            )
            out = self.llm.complete(prompt)
            if out.strip():
                return out.strip()

        eval_result = self._try_eval_expression(problem.problem_text)
        if eval_result:
            return eval_result

        return (
            "Fallback solution: I could not compute a strict symbolic answer without an LLM. "
            "Use the retrieved formulas and apply the suggested strategy step-by-step."
        )
