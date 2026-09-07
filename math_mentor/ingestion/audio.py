from __future__ import annotations

import os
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

    # delete=False + manual cleanup: on Windows, a file opened with delete=True
    # cannot be reopened by sr.AudioFile while the handle is still held open
    # (NamedTemporaryFile keeps an exclusive lock) — this raises PermissionError
    # on every call. POSIX allows the reopen, which is why this only surfaces
    # on Windows. Closing before reopening, then removing manually, works on both.
    temp_path = None
    try:
        with NamedTemporaryFile(suffix=".wav", delete=False) as temp_audio:
            temp_audio.write(audio_bytes)
            temp_path = temp_audio.name

        with sr.AudioFile(temp_path) as source:
            audio_data = recognizer.record(source)

        try:
            raw = recognizer.recognize_google(audio_data)
            raw = _normalize_math_phrases(raw.strip().lower())
            confidence = 0.75 if raw else 0.0
        except Exception as exc:
            raw = ""
            confidence = 0.0
            warnings.append(f"ASR failed: {exc}")
    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)

    if confidence < 0.5:
        warnings.append("Low ASR confidence. Please verify transcript.")

    return ExtractionResult(raw_text=raw, confidence=confidence, source="audio", warnings=warnings)
