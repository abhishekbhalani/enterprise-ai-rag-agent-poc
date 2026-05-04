from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime, UTC
from typing import Any
import uuid


@dataclass
class Span:
    name: str
    started_at: str
    ended_at: str | None = None
    attributes: dict[str, Any] = field(default_factory=dict)


@dataclass
class Trace:
    trace_id: str
    created_at: str
    spans: list[Span] = field(default_factory=list)


class TraceStore:
    def __init__(self) -> None:
        self._store: dict[str, Trace] = {}

    def create_trace(self) -> Trace:
        trace_id = str(uuid.uuid4())
        trace = Trace(trace_id=trace_id, created_at=_now())
        self._store[trace_id] = trace
        return trace

    def start_span(self, trace_id: str, name: str, attributes: dict[str, Any] | None = None) -> int:
        span = Span(name=name, started_at=_now(), attributes=attributes or {})
        self._store[trace_id].spans.append(span)
        return len(self._store[trace_id].spans) - 1

    def end_span(self, trace_id: str, span_index: int, attributes: dict[str, Any] | None = None) -> None:
        span = self._store[trace_id].spans[span_index]
        if attributes:
            span.attributes.update(attributes)
        span.ended_at = _now()

    def get_trace(self, trace_id: str) -> dict[str, Any] | None:
        trace = self._store.get(trace_id)
        if not trace:
            return None
        return {
            "trace_id": trace.trace_id,
            "created_at": trace.created_at,
            "spans": [
                {
                    "name": s.name,
                    "started_at": s.started_at,
                    "ended_at": s.ended_at,
                    "attributes": s.attributes,
                }
                for s in trace.spans
            ],
        }


def _now() -> str:
    return datetime.now(UTC).isoformat()
