from __future__ import annotations
import re

from app.llm import LLMClient


class PromptCompressor:
    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm

    def optimize(self, message: str, max_chars: int = 700) -> str:
        text = re.sub(r"\s+", " ", message).strip()
        llm_candidate = self._llm_optimize(text, max_chars)
        det_candidate = self._deterministic_optimize(text, max_chars)
        candidates = [c for c in [llm_candidate, det_candidate] if c]
        if not candidates:
            candidates = [text]

        # Prefer the shortest candidate that still carries useful content.
        optimized = min(candidates, key=len)
        if len(optimized) > max_chars:
            optimized = optimized[:max_chars].rstrip()

        # Never return a longer prompt than input.
        if len(optimized) >= len(text):
            optimized = self._force_compact(text, max_chars)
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
        optimized = PromptCompressor._compact_phrases(optimized)
        if not optimized:
            optimized = text[:max_chars]
        return optimized[:max_chars].strip()

    @staticmethod
    def _force_compact(text: str, max_chars: int) -> str:
        compact = PromptCompressor._compact_phrases(text)
        if len(compact) < len(text):
            return compact[:max_chars].strip()

        # Fallback structural compression when text is one long sentence.
        sentence = compact.rstrip(".")
        fallback = f"Goal: {sentence}. Output: concise, practical."
        return fallback[:max_chars].strip()

    @staticmethod
    def _compact_phrases(text: str) -> str:
        compact = text
        replacements = {
            r"\bvery\b": "",
            r"\breally\b": "",
            r"\bplease\b": "",
            r"\bkindly\b": "",
            r"\benterprise AI POC\b": "enterprise AI PoC",
            r"\brollout guidance\b": "rollout plan",
            r"\bKeep output concise and practical\b": "Output concise and practical",
            r"\s{2,}": " ",
            r"\s+([,.;:])": r"\1",
        }
        for pattern, repl in replacements.items():
            compact = re.sub(pattern, repl, compact, flags=re.IGNORECASE)
        return compact.strip(" .") + "."
