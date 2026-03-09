from __future__ import annotations

from io import BytesIO
from PIL import Image
import pytesseract

from math_mentor.models.schemas import ExtractionResult


def extract_from_image(image_bytes: bytes) -> ExtractionResult:
    warnings = []
    try:
        image = Image.open(BytesIO(image_bytes))
        raw_text = pytesseract.image_to_string(image).strip()
    except Exception as exc:
        raw_text = ""
        warnings.append(f"OCR failed: {exc}")

    alpha_chars = sum(ch.isalnum() for ch in raw_text)
    confidence = min(1.0, alpha_chars / 120.0) if raw_text else 0.0
    if confidence < 0.45:
        warnings.append("Low OCR confidence. Please verify extracted text.")

    return ExtractionResult(raw_text=raw_text, confidence=confidence, source="image", warnings=warnings)
