from pydantic import BaseModel, Field
from typing import List


class AskRequest(BaseModel):
    question: str = Field(..., min_length=3)
    top_k: int = Field(default=3, ge=1, le=10)


class Citation(BaseModel):
    source_id: str
    score: float
    snippet: str


class AskResponse(BaseModel):
    trace_id: str
    answer: str
    citations: List[Citation]
    latency_ms: int


class PromptOptimizeRequest(BaseModel):
    message: str = Field(..., min_length=3)
    max_chars: int = Field(default=700, ge=120, le=4000)


class PromptOptimizeResponse(BaseModel):
    trace_id: str
    optimized_message: str
    original_chars: int
    optimized_chars: int
    compression_ratio: float
    latency_ms: int


class EvalCase(BaseModel):
    id: str
    question: str
    expected_keywords: list[str]
