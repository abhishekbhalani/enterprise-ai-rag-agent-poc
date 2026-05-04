from __future__ import annotations
from dataclasses import dataclass
import json
from pathlib import Path
import math
import re


DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "sample_docs.jsonl"
TOKEN_RE = re.compile(r"[a-zA-Z0-9_]+")


@dataclass
class RetrievedDoc:
    source_id: str
    score: float
    text: str


class InMemoryRetriever:
    def __init__(self) -> None:
        self.docs: list[dict[str, str]] = self._load_docs()

    def search(self, query: str, top_k: int = 3) -> list[RetrievedDoc]:
        q_tokens = _tokenize(query)
        scored = []
        for d in self.docs:
            d_tokens = _tokenize(d["text"])
            score = _cosine_overlap(q_tokens, d_tokens)
            if score > 0:
                scored.append(RetrievedDoc(source_id=d["id"], score=score, text=d["text"]))
        scored.sort(key=lambda x: x.score, reverse=True)
        return scored[:top_k]

    @staticmethod
    def _load_docs() -> list[dict[str, str]]:
        if not DATA_FILE.exists():
            return []
        docs = []
        for line in DATA_FILE.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            docs.append(json.loads(line))
        return docs


def _tokenize(text: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for token in TOKEN_RE.findall(text.lower()):
        counts[token] = counts.get(token, 0) + 1
    return counts


def _cosine_overlap(a: dict[str, int], b: dict[str, int]) -> float:
    if not a or not b:
        return 0.0
    dot = 0.0
    a_norm = 0.0
    b_norm = 0.0
    for k, v in a.items():
        a_norm += v * v
        dot += v * b.get(k, 0)
    for v in b.values():
        b_norm += v * v
    denom = math.sqrt(a_norm) * math.sqrt(b_norm)
    return (dot / denom) if denom else 0.0
