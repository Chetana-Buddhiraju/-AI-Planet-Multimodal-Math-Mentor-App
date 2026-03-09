from __future__ import annotations

from tempfile import NamedTemporaryFile
import speech_recognition as sr

from math_mentor.models.schemas import ExtractionResult


MATH_PHRASE_FIXES = {
    "raise to": "raised to",
    "square route": "square root",
    "into": "*",
}


def _normalize_math_phrases(text: str) -> str:
    out = text
    for src, dst in MATH_PHRASE_FIXES.items():
        out = out.replace(src, dst)
    return out


def extract_from_audio(audio_bytes: bytes) -> ExtractionResult:
    recognizer = sr.Recognizer()
    warnings = []

    with NamedTemporaryFile(suffix=".wav", delete=True) as temp_audio:
        temp_audio.write(audio_bytes)
        temp_audio.flush()

        with sr.AudioFile(temp_audio.name) as source:
            audio_data = recognizer.record(source)

        try:
            raw = recognizer.recognize_google(audio_data)
            raw = _normalize_math_phrases(raw.strip().lower())
            confidence = 0.75 if raw else 0.0
        except Exception as exc:
            raw = ""
            confidence = 0.0
            warnings.append(f"ASR failed: {exc}")

    if confidence < 0.5:
        warnings.append("Low ASR confidence. Please verify transcript.")

    return ExtractionResult(raw_text=raw, confidence=confidence, source="audio", warnings=warnings)
