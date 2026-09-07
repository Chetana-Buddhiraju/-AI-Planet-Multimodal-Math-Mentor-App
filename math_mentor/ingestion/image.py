from __future__ import annotations

from io import BytesIO
from PIL import Image
import pytesseract

from math_mentor.models.schemas import ExtractionResult


def extract_from_image(image_bytes: bytes) -> ExtractionResult:
    warnings = []
    raw_text = ""
    confidence = 0.0
    try:
        image = Image.open(BytesIO(image_bytes))
        data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
        words = [w for w in data["text"] if w.strip()]
        raw_text = " ".join(words).strip()
        word_confs = [int(c) for c, w in zip(data["conf"], data["text"]) if w.strip() and int(c) >= 0]
        confidence = (sum(word_confs) / len(word_confs) / 100.0) if word_confs else 0.0
    except Exception as exc:
        warnings.append(f"OCR failed: {exc}")

    if confidence < 0.45:
        warnings.append("Low OCR confidence. Please verify extracted text.")

    return ExtractionResult(raw_text=raw_text, confidence=confidence, source="image", warnings=warnings)
