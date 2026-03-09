from __future__ import annotations

from typing import Dict, List

from math_mentor.models.schemas import MemoryRecord


def build_correction_patterns(records: List[MemoryRecord]) -> Dict[str, str]:
    patterns: Dict[str, str] = {}
    for r in records:
        if not r.feedback:
            continue
        feedback = r.feedback.lower()
        if "ocr" in feedback and "sqrt" not in r.parsed_question.problem_text:
            patterns["square route"] = "square root"
        if "power" in feedback:
            patterns["raise to"] = "raised to"
    return patterns


def apply_patterns(text: str, patterns: Dict[str, str]) -> str:
    fixed = text
    for k, v in patterns.items():
        fixed = fixed.replace(k, v)
    return fixed
