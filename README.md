---
title: AI Planet Math Mentor
emoji: brain
colorFrom: blue
colorTo: indigo
sdk: streamlit
sdk_version: 1.45.1
app_file: app.py
pinned: false
---

# Reliable Multimodal Math Mentor

A Streamlit app that takes a JEE-style math problem as text, a photo, or a voice recording, and
walks it through a 5-agent pipeline (parse → route → solve → verify → explain), grounded in a
curated math knowledge base via RAG, with a human-in-the-loop gate whenever the system isn't
confident enough to just answer.

![Demo: the real app, plus real bugs found and fixed along the way](assets/demo.gif)

- Multimodal input: text, image OCR (Tesseract), audio ASR (Google speech recognition)
- 5-agent pipeline: Parser, Intent Router, Solver, Verifier, Explainer
- RAG retrieval from a curated math knowledge base (TF-IDF, fully local — no vector DB needed)
- HITL gate on low extraction confidence, ambiguous input, low verifier confidence, or a forced recheck
- Runtime memory (JSONL) for similar-problem reuse and user-feedback-driven correction patterns
- Runs fully offline without an API key (rule-based parser/router, safe local eval as a solver
  fallback, templated explanations) — an `OPENAI_API_KEY` upgrades solver/verifier/explainer
  quality but isn't required to see the whole pipeline work

## Architecture

```mermaid
flowchart TD
    A[Student Input\nText/Image/Audio] --> B[Ingestion Layer\nOCR/ASR/Text]
    B --> C[Extraction Preview + User Edit]
    C --> D[Parser Agent]
    D -->|ambiguous| H[HITL Gate]
    D --> E[Intent Router Agent]
    E --> F[RAG Retriever\nChunk + Embed + Search]
    F --> G[Solver Agent]
    G --> I[Verifier Agent]
    I -->|low confidence| H
    I --> J[Explainer Agent]
    J --> K[Final Answer + Explanation + Confidence]
    K --> L[User Feedback]
    L --> M[Memory Store\nCases + Patterns]
    M --> G
    M --> D
```

## Real bugs found while testing this end-to-end

I ran the actual app (not just the underlying functions) against a real uploaded photo and a
real recorded `.wav` question, driving the live Streamlit UI, rather than just trusting the code.
Found three genuine issues this way:

- **OCR confidence was measuring text length, not correctness.** `extract_from_image` computed
  confidence as `alphanumeric_chars / 120`, so a perfectly correct short OCR read like `16+21=?`
  scored 0.03 and got flagged as "low confidence" purely for being short. Fixed to use
  Tesseract's own per-word confidence scores (`image_to_data`) instead of a character-count
  heuristic — the same correct extraction now scores 0.49, no false warning.
- **The audio path crashed on every single upload on Windows.** `extract_from_audio` opened the
  temp `.wav` with `NamedTemporaryFile(delete=True)` and then tried to reopen it for reading
  inside the same `with` block — that reopen is allowed on POSIX but raises `PermissionError` on
  Windows, since the file is still held open. Fixed by closing the temp file before reopening it,
  then cleaning it up manually. Verified against a real recording afterward: transcript
  `"what is 4 + 10"` at 0.75 confidence.
- **Image OCR failed outright the first time I ran the real app**, with "tesseract is not
  installed or it's not in your PATH" — even though Tesseract *was* installed. The standard
  Windows installer doesn't add it to `PATH` (unlike `packages.txt` on Linux, which does this
  automatically for Streamlit Cloud/HF Spaces). Fixed by having `extract_from_image` fall back to
  Tesseract's default Windows install locations when it's not already on `PATH`, so `streamlit
  run app.py` works right after a normal Tesseract install with no manual configuration.

All three are visible in the demo GIF above, with the real before/after numbers, captured from
the actual running app via a Playwright-driven browser, not staged.

## Repo Structure

```text
.
|-- app.py
|-- architecture.mmd
|-- requirements.txt
|-- packages.txt
|-- runtime.txt
|-- .streamlit/config.toml
|-- .env.example
|-- assets/demo.gif
|-- data/
|   |-- knowledge/                 # 11 curated docs for RAG
|   `-- memory/memory.jsonl        # runtime memory store (auto-created)
`-- math_mentor/
    |-- config.py
    |-- core/pipeline.py
    |-- llm/client.py
    |-- ingestion/{text.py,image.py,audio.py}
    |-- rag/{knowledge_loader.py,vector_store.py,retriever.py}
    |-- memory/{store.py,patterns.py}
    |-- hitl/manager.py
    |-- agents/{parser.py,router.py,solver.py,verifier.py,explainer.py}
    `-- models/schemas.py
```

## Local Setup

1. Create and activate a virtual env.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Copy env vars:
   ```bash
   cp .env.example .env
   ```
4. Optional: set `OPENAI_API_KEY` for better solver/verifier/explainer quality.
5. **Image OCR requires the Tesseract binary separately** (it's not a pip package):
   - Windows: install from [UB-Mannheim's Tesseract build](https://github.com/UB-Mannheim/tesseract/wiki) — the app auto-detects the standard install location (`C:\Program Files\Tesseract-OCR\`), so no `PATH`/config changes are needed for a default install. A non-standard install path still needs `pytesseract.pytesseract.tesseract_cmd` set manually.
   - Linux: `packages.txt` (`tesseract-ocr`, `libgl1`) handles this automatically on Streamlit Cloud/HF Spaces; locally, `apt install tesseract-ocr`.
   - macOS: `brew install tesseract` (installs onto `PATH` directly).
6. Run:
   ```bash
   streamlit run app.py
   ```

## Deployment Files

- `.streamlit/config.toml` for production Streamlit behavior.
- `packages.txt` for system dependencies (`tesseract-ocr`, `libgl1`) on Linux-based hosts.
- `runtime.txt` to pin the Python version.
- HF Spaces frontmatter at the top of this `README.md`.

## Deploy to Streamlit Cloud

1. Push this repo to GitHub.
2. In Streamlit Cloud, choose **New app** and select this repo.
3. Set main file path to `app.py`.
4. Add secrets:
   - `OPENAI_API_KEY` (optional but recommended)
   - `OPENAI_MODEL` (optional)
   - `MEMORY_FILE=data/memory/memory.jsonl`
   - `KNOWLEDGE_DIR=data/knowledge`
   - `TOP_K=4`
5. Deploy.

## Deploy to Hugging Face Spaces

1. Create a new Space (SDK: **Streamlit**).
2. Push this repo to the Space.
3. In Space settings, add the same Variables/Secrets as above.
4. The Space auto-builds using `requirements.txt`, `packages.txt`, and `runtime.txt`.

## Notes

- Audio ASR uses `speech_recognition`'s Google recognizer with WAV uploads — it makes a live
  network call, so it needs internet access even in local/no-API-key mode.
- If retrieval returns no relevant context, the UI intentionally avoids fabricating citations.
- The bugs above were found by testing against real files, not synthetic ones — the fixes
  are in `math_mentor/ingestion/image.py` and `math_mentor/ingestion/audio.py`.

## Feature-to-code map

- Multimodal parsing + editable extraction preview: `app.py`, `math_mentor/ingestion/*`
- Parser agent structured output: `math_mentor/agents/parser.py`
- RAG chunk/embed/vector retrieval + source panel: `math_mentor/rag/*` + the UI's retrieved-context panel
- 5-agent system: `math_mentor/agents/*`
- HITL gates: `math_mentor/hitl/manager.py` + the UI's warning/error states
- Memory + pattern reuse + feedback signals: `math_mentor/memory/*` + pipeline runtime usage
- Architecture diagram: `architecture.mmd` (rendered above)
