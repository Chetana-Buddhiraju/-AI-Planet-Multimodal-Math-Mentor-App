from __future__ import annotations

from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class InputMode(str, Enum):
    text = "Text"
    image = "Image"
    audio = "Audio"


class ExtractionResult(BaseModel):
    raw_text: str
    confidence: float = Field(ge=0.0, le=1.0)
    source: str
    warnings: List[str] = Field(default_factory=list)


class StructuredProblem(BaseModel):
    problem_text: str
    topic: str
    variables: List[str] = Field(default_factory=list)
    constraints: List[str] = Field(default_factory=list)
    needs_clarification: bool = False
    clarification_reason: Optional[str] = None


class RetrievedChunk(BaseModel):
    chunk_id: str
    source: str
    content: str
    score: float


class AgentStep(BaseModel):
    agent: str
    status: str
    reason: str
    output_summary: str
    confidence: float


class VerificationReport(BaseModel):
    is_correct: bool
    confidence: float
    concerns: List[str] = Field(default_factory=list)


class SolutionResult(BaseModel):
    final_answer: str
    explanation: str
    confidence: float
    needs_hitl: bool
    hitl_reason: Optional[str] = None
    retrieved_sources: List[RetrievedChunk] = Field(default_factory=list)
    trace: List[AgentStep] = Field(default_factory=list)


class MemoryRecord(BaseModel):
    input_source: str
    original_input: str
    parsed_question: StructuredProblem
    retrieved_context: List[RetrievedChunk]
    final_answer: str
    verifier_outcome: VerificationReport
    feedback: Optional[str] = None
