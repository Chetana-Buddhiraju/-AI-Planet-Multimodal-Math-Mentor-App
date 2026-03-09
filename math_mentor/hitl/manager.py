from __future__ import annotations


def extraction_needs_hitl(confidence: float) -> bool:
    return confidence < 0.45


def verifier_needs_hitl(confidence: float, force_recheck: bool = False) -> bool:
    return force_recheck or confidence < 0.6
