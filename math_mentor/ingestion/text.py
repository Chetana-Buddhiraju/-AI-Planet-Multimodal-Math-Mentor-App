from math_mentor.models.schemas import ExtractionResult


def extract_from_text(text: str) -> ExtractionResult:
    cleaned = (text or "").strip()
    confidence = 1.0 if cleaned else 0.0
    warnings = [] if cleaned else ["Empty text input."]
    return ExtractionResult(raw_text=cleaned, confidence=confidence, source="text", warnings=warnings)
