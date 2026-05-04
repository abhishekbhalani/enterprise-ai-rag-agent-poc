# Enterprise AI POC (RAG + Agentic)

Hands-on starter for an enterprise-grade AI architecture demo:

- FastAPI backend
- Retrieval-augmented generation (in-memory index)
- Agent flow with tool-calling style delegation
- Local-first LLM adapters (Ollama / LM Studio compatible OpenAI endpoint)
- Evaluation harness (quality, latency, cost proxy)
- Basic observability with trace IDs and structured spans

## 1) Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e .[dev]
```

Copy `.env.example` to `.env` and set values.

## 2) Run API

```bash
uvicorn app.main:app --reload --port 8000
```

## 3) API Endpoints

- `GET /health`
- `POST /v1/ask`
- `POST /v1/optimize-prompt`
- `GET /v1/traces/{trace_id}`

## 4) Example Request

```bash
curl -X POST "http://localhost:8000/v1/ask" ^
  -H "Content-Type: application/json" ^
  -d "{\"question\":\"What is OpenText AI Engineering and Enablement mission?\",\"top_k\":3}"
```

## 5) Run Evaluation

```bash
python eval/run_eval.py
```

Outputs per-case and aggregate metrics:
- exact-match proxy (keyword overlap)
- retrieval hit rate
- average latency

## 6) Prompt Compression Example

```bash
curl -X POST "http://localhost:8000/v1/optimize-prompt" ^
  -H "Content-Type: application/json" ^
  -d "{\"message\":\"Build a secure enterprise AI POC with RAG, agent tools, evaluation, observability, and rollout guidance.\",\"max_chars\":180}"
```

## Architecture

1. API receives question and creates trace
2. Retriever fetches top-k relevant chunks
3. Agent decides to answer from context or ask fallback
4. LLM client composes final response
5. Spans and metadata saved in memory for inspection

## UI Status

There is currently no frontend UI in this repository. The project is API-first for architecture and backend validation.

## Postman

Import this collection:

- `postman/enterprise-ai-poc.postman_collection.json`

Use flow:
1. Call `Ask (RAG + Agent)` or `Optimize Prompt`
2. Copy returned `trace_id`
3. Set `traceId` variable and call `Get Trace By ID`

## Phase 2 Plan (Attractor-inspired)

See:

- `docs/PHASE2_ATTRACTOR_PLAN.md`
