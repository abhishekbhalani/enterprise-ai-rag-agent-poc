from __future__ import annotations
import json
from pathlib import Path
from statistics import mean
from time import perf_counter

from app.retrieval import InMemoryRetriever
from app.agents import EnterpriseAgent
from app.llm import LLMClient
from app.config import get_settings


DATASET = Path(__file__).resolve().parent / "dataset.jsonl"


def load_cases() -> list[dict]:
    lines = DATASET.read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def keyword_hit_ratio(answer: str, expected_keywords: list[str]) -> float:
    lower = answer.lower()
    hits = sum(1 for k in expected_keywords if k.lower() in lower)
    return hits / max(len(expected_keywords), 1)


def main() -> None:
    retriever = InMemoryRetriever()
    agent = EnterpriseAgent(llm=LLMClient(get_settings()))
    cases = load_cases()

    latencies: list[float] = []
    hit_ratios: list[float] = []
    retrieval_hits: list[int] = []

    for case in cases:
        started = perf_counter()
        docs = retriever.search(case["question"], top_k=3)
        answer = agent.run(case["question"], docs)
        elapsed_ms = (perf_counter() - started) * 1000
        ratio = keyword_hit_ratio(answer, case["expected_keywords"])
        retr_hit = 1 if docs else 0

        latencies.append(elapsed_ms)
        hit_ratios.append(ratio)
        retrieval_hits.append(retr_hit)

        print(
            f"{case['id']}: latency_ms={elapsed_ms:.1f}, "
            f"keyword_hit_ratio={ratio:.2f}, retrieval_hit={retr_hit}"
        )

    print("\nAggregate:")
    print(f"- avg_latency_ms: {mean(latencies):.1f}")
    print(f"- avg_keyword_hit_ratio: {mean(hit_ratios):.2f}")
    print(f"- retrieval_hit_rate: {mean(retrieval_hits):.2f}")


if __name__ == "__main__":
    main()
