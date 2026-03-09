from __future__ import annotations

from math_mentor.agents.base import Agent
from math_mentor.models.schemas import StructuredProblem


class IntentRouterAgent(Agent):
    name = "Intent Router Agent"

    def run(self, problem: StructuredProblem) -> str:
        if problem.topic == "probability":
            return "Use counting rules, sample space, then probability formula."
        if problem.topic == "calculus":
            return "Apply derivative/limit identities and verify boundary conditions."
        if problem.topic == "linear_algebra":
            return "Use matrix properties and determinant/rank checks."
        return "Use algebraic simplification and equation-solving steps."
