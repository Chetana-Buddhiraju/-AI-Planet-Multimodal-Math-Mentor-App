from __future__ import annotations

from typing import Dict, List, Tuple

from math_mentor.agents.explainer import ExplainerAgent
from math_mentor.agents.parser import ParserAgent
from math_mentor.agents.router import IntentRouterAgent
from math_mentor.agents.solver import SolverAgent
from math_mentor.agents.verifier import VerifierAgent
from math_mentor.config import Settings
from math_mentor.hitl.manager import extraction_needs_hitl, verifier_needs_hitl
from math_mentor.ingestion.audio import extract_from_audio
from math_mentor.ingestion.image import extract_from_image
from math_mentor.ingestion.text import extract_from_text
from math_mentor.llm.client import LLMClient
from math_mentor.memory.patterns import apply_patterns, build_correction_patterns
from math_mentor.memory.store import MemoryStore
from math_mentor.models.schemas import (
    AgentStep,
    ExtractionResult,
    InputMode,
    MemoryRecord,
    SolutionResult,
)
from math_mentor.rag.retriever import Retriever


class MathMentorPipeline:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.llm = LLMClient(settings.openai_api_key, settings.openai_model)
        self.retriever = Retriever(settings.knowledge_dir, settings.top_k)
        self.memory = MemoryStore(settings.memory_file)
        self.parser = ParserAgent()
        self.router = IntentRouterAgent()
        self.solver = SolverAgent(self.llm)
        self.verifier = VerifierAgent(self.llm)
        self.explainer = ExplainerAgent(self.llm)

    def extract(self, mode: InputMode, text: str = "", image_bytes: bytes = b"", audio_bytes: bytes = b"") -> ExtractionResult:
        if mode == InputMode.text:
            return extract_from_text(text)
        if mode == InputMode.image:
            return extract_from_image(image_bytes)
        return extract_from_audio(audio_bytes)

    def solve(self, extraction: ExtractionResult, confirmed_text: str, force_recheck: bool = False) -> Tuple[SolutionResult, Dict]:
        trace: List[AgentStep] = []

        patterns = build_correction_patterns(self.memory.all_records())
        normalized_text = apply_patterns(confirmed_text.strip(), patterns)

        hitl_reason = None
        if extraction_needs_hitl(extraction.confidence):
            hitl_reason = "Low OCR/ASR confidence."

        parsed = self.parser.run(normalized_text)
        trace.append(
            AgentStep(
                agent=self.parser.name,
                status="ok",
                reason="Parsed cleaned input into structured fields.",
                output_summary=f"topic={parsed.topic}, vars={parsed.variables}, clarify={parsed.needs_clarification}",
                confidence=0.8 if not parsed.needs_clarification else 0.4,
            )
        )

        if parsed.needs_clarification:
            hitl_reason = parsed.clarification_reason or "Parser flagged ambiguity."

        retrieved = self.retriever.retrieve(parsed.problem_text)
        trace.append(
            AgentStep(
                agent="RAG Retriever",
                status="ok",
                reason="Retrieved top relevant chunks from knowledge base.",
                output_summary=f"retrieved_chunks={len(retrieved)}",
                confidence=0.85 if retrieved else 0.3,
            )
        )

        strategy = self.router.run(parsed)
        trace.append(
            AgentStep(
                agent=self.router.name,
                status="ok",
                reason="Routed to topic-specific solving strategy.",
                output_summary=strategy,
                confidence=0.8,
            )
        )

        similar = self.memory.similar_problems(parsed.problem_text)
        memory_hints = [f"Past answer pattern: {r.final_answer[:180]}" for r in similar]

        draft = self.solver.run(parsed, strategy, retrieved, memory_hints)
        trace.append(
            AgentStep(
                agent=self.solver.name,
                status="ok",
                reason="Generated solution from strategy + RAG + memory hints.",
                output_summary=draft[:220],
                confidence=0.75,
            )
        )

        verification = self.verifier.run(parsed, draft)
        trace.append(
            AgentStep(
                agent=self.verifier.name,
                status="ok",
                reason="Checked correctness, constraints, and edge-case confidence.",
                output_summary=f"is_correct={verification.is_correct}; concerns={verification.concerns}",
                confidence=verification.confidence,
            )
        )

        explanation = self.explainer.run(parsed, draft, retrieved)
        trace.append(
            AgentStep(
                agent=self.explainer.name,
                status="ok",
                reason="Created student-friendly explanation.",
                output_summary=explanation[:220],
                confidence=0.85,
            )
        )

        needs_hitl = bool(hitl_reason) or verifier_needs_hitl(verification.confidence, force_recheck)
        if not hitl_reason and needs_hitl:
            hitl_reason = "Verifier confidence is low. Please review or edit."

        result = SolutionResult(
            final_answer=draft,
            explanation=explanation,
            confidence=verification.confidence,
            needs_hitl=needs_hitl,
            hitl_reason=hitl_reason,
            retrieved_sources=retrieved,
            trace=trace,
        )

        self.memory.add(
            MemoryRecord(
                input_source=extraction.source,
                original_input=extraction.raw_text,
                parsed_question=parsed,
                retrieved_context=retrieved,
                final_answer=draft,
                verifier_outcome=verification,
            )
        )

        extras = {
            "parsed": parsed,
            "verification": verification,
            "similar_memory_count": len(similar),
            "normalized_text": normalized_text,
        }
        return result, extras

    def attach_feedback(self, latest_feedback: str) -> None:
        records = self.memory.all_records()
        if not records:
            return
        latest = records[-1]
        latest.feedback = latest_feedback
        self.memory.path.write_text(
            "\n".join(r.model_dump_json() for r in records[:-1] + [latest]) + "\n",
            encoding="utf-8",
        )
