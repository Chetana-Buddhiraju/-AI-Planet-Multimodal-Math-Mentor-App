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

# AI Planet - Reliable Multimodal Math Mentor

A modular Streamlit app implementing the assignment requirements:
- Multimodal input: text, image OCR, audio ASR
- 5-agent pipeline: Parser, Intent Router, Solver, Verifier, Explainer
- RAG retrieval from a curated math knowledge base
- HITL triggers on low confidence / ambiguity / forced recheck
- Runtime memory for similar-problem reuse and correction patterns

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
|-- data/
|   |-- knowledge/                 # 10+ curated docs for RAG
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
5. Run:
   ```bash
   streamlit run app.py
   ```

## Deployment Files Added

- `.streamlit/config.toml` for production Streamlit behavior.
- `packages.txt` for system dependencies (`tesseract-ocr`, `libgl1`).
- `runtime.txt` to pin Python version.
- HF Spaces frontmatter at top of this `README.md`.

## Deploy to Streamlit Cloud

1. Push this repo to GitHub.
2. In Streamlit Cloud, choose **New app** and select this repo.
3. Set main file path to `app.py`.
4. Add secrets in Streamlit Cloud:
   - `OPENAI_API_KEY` (optional but recommended)
   - `OPENAI_MODEL` (optional)
   - `MEMORY_FILE=data/memory/memory.jsonl`
   - `KNOWLEDGE_DIR=data/knowledge`
   - `TOP_K=4`
5. Deploy.

## Deploy to Hugging Face Spaces

1. Create a new Space (SDK: **Streamlit**).
2. Push this repo to the Space.
3. In Space settings, add Variables/Secrets:
   - `OPENAI_API_KEY` (optional but recommended)
   - `OPENAI_MODEL`
   - `MEMORY_FILE=data/memory/memory.jsonl`
   - `KNOWLEDGE_DIR=data/knowledge`
   - `TOP_K=4`
4. Space will auto-build using `requirements.txt`, `packages.txt`, and `runtime.txt`.

## Notes

- OCR uses `pytesseract` and requires Tesseract binary; `packages.txt` handles this on Linux-based hosts.
- Audio ASR uses `speech_recognition` Google recognizer with WAV uploads.
- If retrieval returns no context, the UI intentionally avoids fake citations.

## Mandatory Feature Mapping

- Multimodal parsing + editable extraction preview: implemented in `app.py` and `ingestion/*`
- Parser agent structured output: `agents/parser.py`
- RAG chunk/embed/vector retrieval + source panel: `rag/*` + UI panel
- 5-agent system: `agents/*`
- HITL gates: `hitl/manager.py` + UI warnings/errors
- Memory + pattern reuse + feedback signals: `memory/*` + pipeline runtime usage
- Architecture diagram: `architecture.mmd`
