---
name: ai-poc-architect
description: Build enterprise AI proof-of-concepts with pragmatic architecture, code-first validation, and measurable quality gates. Use when designing or implementing RAG, agent orchestration, prompt evaluation, and observability.
disable-model-invocation: true
---

# AI POC Architect

## Goal
Ship a small, production-minded POC that proves business value, architecture viability, and operational readiness.

## Default deliverables
1. Problem framing and success metrics
2. Minimal architecture diagram (components and data flow)
3. Working code path (happy path + failure handling)
4. Evaluation harness (quality + latency + cost)
5. Observability hooks (trace IDs, prompt/version metadata)
6. Next-step hardening plan

## POC workflow
1. Define one enterprise use case and non-goals.
2. Build one retrieval pipeline and one agent flow.
3. Add guardrails (prompt constraints, tool allowlist, fallback).
4. Evaluate with a small labeled dataset.
5. Report quality, latency, and cost with clear pass/fail gates.

## Architecture checklist
- RAG: chunking, retrieval strategy, rerank optional, citation output
- Agenting: explicit tool schema, timeout, retry, circuit breaker
- Prompting: system template, versioning, deterministic slots
- Security: PII handling, access boundary, auditability
- Ops: logs, traces, and error budget candidates

## Token-optimized prompt template
Use this format for agent chats:

```text
ROLE: <one line>
GOAL: <one line measurable outcome>
CONTEXT: <3-6 bullets max>
CONSTRAINTS: <latency/cost/security limits>
INPUT: <structured data only>
OUTPUT_FORMAT: <strict JSON or bullet schema>
DONE_WHEN: <exit criteria>
```

## Token-optimized output policy
- Keep to requested output format only.
- No restating input unless required.
- Max 5 bullets unless user asks for detail.
- End with one "Next action" line.

## Cost tactics
- Prefer local inference for summarize/rewrite/classify tasks.
- Use stronger hosted models only for reasoning bottlenecks.
- Cache retrieval results and prompt fragments.
- Store reusable system prompts and few-shot examples once.
