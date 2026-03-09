from __future__ import annotations

from math_mentor.agents.base import Agent
from math_mentor.llm.client import LLMClient
from math_mentor.models.schemas import StructuredProblem, VerificationReport


class VerifierAgent(Agent):
    name = "Verifier / Critic Agent"

    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm

    def run(self, problem: StructuredProblem, draft_solution: str) -> VerificationReport:
        concerns = []
        confidence = 0.75

        if len(draft_solution.strip()) < 20:
            concerns.append("Solution is too short.")
            confidence -= 0.25

        for c in problem.constraints:
            if c and c not in draft_solution:
                concerns.append(f"Constraint not explicitly validated: {c}")
                confidence -= 0.1

        if self.llm.enabled:
            prompt = (
                "Verify this math solution for correctness and edge cases.\n"
                f"Problem: {problem.problem_text}\n"
                f"Draft solution: {draft_solution}\n"
                "Return only one line in format: SCORE=<0-1>; NOTE=<short note>."
            )
            result = self.llm.complete(prompt)
            if "SCORE=" in result:
                try:
                    score_str = result.split("SCORE=")[1].split(";")[0].strip()
                    confidence = min(confidence, float(score_str))
                except Exception:
                    pass
                note = result.split("NOTE=")[-1].strip() if "NOTE=" in result else ""
                if note:
                    concerns.append(note)

        confidence = max(0.0, min(1.0, confidence))
        return VerificationReport(is_correct=confidence >= 0.6, confidence=confidence, concerns=concerns)
