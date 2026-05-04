from fastapi.testclient import TestClient
from app.main import app


client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"


def test_ask() -> None:
    payload = {"question": "What should enterprise RAG include?", "top_k": 3}
    response = client.post("/v1/ask", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert "trace_id" in body
    assert isinstance(body["citations"], list)
    assert "answer" in body


def test_optimize_prompt() -> None:
    payload = {
        "message": (
            "We need an enterprise AI POC with RAG, agent orchestration, evaluation, "
            "observability, security controls, and clear delivery milestones. "
            "Please keep output concise."
        ),
        "max_chars": 140,
    }
    response = client.post("/v1/optimize-prompt", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert "trace_id" in body
    assert body["optimized_chars"] < body["original_chars"]
    assert body["optimized_chars"] <= 140
    assert body["compression_ratio"] <= 1.0
    assert body["latency_ms"] >= 1
