from __future__ import annotations

import shutil
import sys
from io import BytesIO
from pathlib import Path
from PIL import Image
import pytesseract

from math_mentor.models.schemas import ExtractionResult

# On Linux (Streamlit Cloud/HF Spaces), packages.txt installs tesseract onto
# PATH automatically. On Windows, the standard installer does not add it to
# PATH, so pytesseract can't find the binary out of the box even though it's
# installed -- this silently breaks every image upload with an "OCR failed"
# error rather than a helpful one. Fall back to the default install locations
# before giving up, so `streamlit run app.py` works right after installing
# Tesseract normally, without requiring a manual PATH edit.
_WINDOWS_TESSERACT_CANDIDATES = [
    r"C:\Program Files\Tesseract-OCR\tesseract.exe",
    r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
]


def _ensure_tesseract_configured() -> None:
    if shutil.which(pytesseract.pytesseract.tesseract_cmd):
        return
    if sys.platform != "win32":
        return
    for candidate in _WINDOWS_TESSERACT_CANDIDATES:
        if Path(candidate).exists():
            pytesseract.pytesseract.tesseract_cmd = candidate
            return


def extract_from_image(image_bytes: bytes) -> ExtractionResult:
    warnings = []
    raw_text = ""
    confidence = 0.0
    try:
        _ensure_tesseract_configured()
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
