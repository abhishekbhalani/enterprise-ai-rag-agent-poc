from __future__ import annotations
from fastapi import FastAPI, HTTPException
from time import perf_counter

from app.config import get_settings
from app.schemas import (
    AskRequest,
    AskResponse,
    Citation,
    PromptOptimizeRequest,
    PromptOptimizeResponse,
)
from app.retrieval import InMemoryRetriever
from app.observability import TraceStore
from app.llm import LLMClient
from app.agents import EnterpriseAgent
from app.prompt_compressor import PromptCompressor


settings = get_settings()
app = FastAPI(title=settings.app_name)
retriever = InMemoryRetriever()
trace_store = TraceStore()
llm_client = LLMClient(settings)
agent = EnterpriseAgent(llm=llm_client)
prompt_compressor = PromptCompressor(llm=llm_client)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "env": settings.app_env}


@app.post("/v1/ask", response_model=AskResponse)
def ask(payload: AskRequest) -> AskResponse:
    started = perf_counter()
    trace = trace_store.create_trace()

    span_retrieval = trace_store.start_span(trace.trace_id, "retrieval", {"top_k": payload.top_k})
    docs = retriever.search(payload.question, top_k=payload.top_k)
    trace_store.end_span(trace.trace_id, span_retrieval, {"retrieved_docs": len(docs)})

    span_agent = trace_store.start_span(trace.trace_id, "agent.generate")
    answer = agent.run(payload.question, docs)
    trace_store.end_span(trace.trace_id, span_agent, {"answer_chars": len(answer)})

    latency_ms = max(1, int((perf_counter() - started) * 1000))
    citations = [
        Citation(source_id=d.source_id, score=round(d.score, 4), snippet=d.text[:200])
        for d in docs
    ]
    return AskResponse(
        trace_id=trace.trace_id,
        answer=answer,
        citations=citations,
        latency_ms=latency_ms,
    )


@app.post("/v1/optimize-prompt", response_model=PromptOptimizeResponse)
def optimize_prompt(payload: PromptOptimizeRequest) -> PromptOptimizeResponse:
    started = perf_counter()
    trace = trace_store.create_trace()
    span = trace_store.start_span(trace.trace_id, "prompt.optimize", {"max_chars": payload.max_chars})

    optimized = prompt_compressor.optimize(payload.message, max_chars=payload.max_chars)
    latency_ms = max(1, int((perf_counter() - started) * 1000))
    original_chars = len(payload.message)
    optimized_chars = len(optimized)
    ratio = round((optimized_chars / original_chars), 4) if original_chars else 1.0

    trace_store.end_span(
        trace.trace_id,
        span,
        {
            "original_chars": original_chars,
            "optimized_chars": optimized_chars,
            "compression_ratio": ratio,
        },
    )
    return PromptOptimizeResponse(
        trace_id=trace.trace_id,
        optimized_message=optimized,
        original_chars=original_chars,
        optimized_chars=optimized_chars,
        compression_ratio=ratio,
        latency_ms=latency_ms,
    )


@app.get("/v1/traces/{trace_id}")
def get_trace(trace_id: str) -> dict:
    trace = trace_store.get_trace(trace_id)
    if not trace:
        raise HTTPException(status_code=404, detail="Trace not found")
    return trace
