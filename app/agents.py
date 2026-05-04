from __future__ import annotations
from app.llm import LLMClient
from app.retrieval import RetrievedDoc


class EnterpriseAgent:
    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm

    def run(self, question: str, docs: list[RetrievedDoc]) -> str:
        if not docs:
            return "No relevant enterprise context found. Please provide more domain documents."

        context = "\n".join([f"[{d.source_id}] {d.text}" for d in docs])
        system_prompt = (
            "You are an enterprise AI architect assistant. "
            "Answer with concise, production-minded guidance. "
            "Always ground answer in provided context. "
            "If unsure, say what is missing."
        )
        user_prompt = (
            f"Question: {question}\n\n"
            f"Context:\n{context}\n\n"
            "Output: 4-6 bullet points and one next action."
        )
        return self.llm.generate(system_prompt=system_prompt, user_prompt=user_prompt)
