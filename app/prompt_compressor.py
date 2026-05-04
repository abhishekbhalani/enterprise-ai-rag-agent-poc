from __future__ import annotations
import re

from app.llm import LLMClient


class PromptCompressor:
    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm

    def optimize(self, message: str, max_chars: int = 700) -> str:
        optimized = self._llm_optimize(message, max_chars)
        if not optimized:
            optimized = self._deterministic_optimize(message, max_chars)
        if len(optimized) > max_chars:
            optimized = optimized[:max_chars].rstrip()
        return optimized

    def _llm_optimize(self, message: str, max_chars: int) -> str:
        system_prompt = (
            "You compress prompts for AI agents. "
            "Keep all requirements, constraints, and acceptance criteria. "
            "Remove repetition and filler. "
            "Output plain text only."
        )
        user_prompt = (
            f"Compress the message below to <= {max_chars} characters.\n"
            "Structure output as: GOAL, CONTEXT, CONSTRAINTS, OUTPUT.\n\n"
            f"Message:\n{message}"
        )
        response = self.llm.generate(system_prompt, user_prompt).strip()
        if not response or "fallback answer" in response.lower():
            return ""
        return response

    @staticmethod
    def _deterministic_optimize(message: str, max_chars: int) -> str:
        text = re.sub(r"\s+", " ", message).strip()
        parts = re.split(r"(?<=[.!?])\s+", text)
        if not parts:
            return text[:max_chars]

        # Keep first sentence for intent and then add most informative unique lines.
        selected: list[str] = []
        seen = set()
        for sentence in parts:
            normalized = re.sub(r"[^a-z0-9 ]", "", sentence.lower()).strip()
            if len(normalized) < 12 or normalized in seen:
                continue
            seen.add(normalized)
            selected.append(sentence)
            candidate = " ".join(selected)
            if len(candidate) >= max_chars:
                break

        optimized = " ".join(selected).strip()
        if not optimized:
            optimized = text[:max_chars]
        return optimized[:max_chars].strip()
