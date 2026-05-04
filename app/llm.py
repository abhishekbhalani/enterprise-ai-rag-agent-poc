from __future__ import annotations
from app.config import Settings
import httpx


class LLMClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        provider = self.settings.llm_provider.lower()
        if provider == "ollama":
            return self._ollama_generate(system_prompt, user_prompt)
        if provider == "lmstudio":
            return self._lmstudio_generate(system_prompt, user_prompt)
        return self._local_fallback(system_prompt, user_prompt)

    def _ollama_generate(self, system_prompt: str, user_prompt: str) -> str:
        url = f"{self.settings.ollama_base_url}/api/generate"
        payload = {
            "model": self.settings.llm_model,
            "prompt": f"{system_prompt}\n\n{user_prompt}",
            "stream": False,
        }
        try:
            response = httpx.post(url, json=payload, timeout=20)
            response.raise_for_status()
            return response.json().get("response", "").strip() or self._local_fallback(system_prompt, user_prompt)
        except Exception:
            return self._local_fallback(system_prompt, user_prompt)

    def _lmstudio_generate(self, system_prompt: str, user_prompt: str) -> str:
        url = f"{self.settings.lmstudio_base_url}/chat/completions"
        payload = {
            "model": self.settings.llm_model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.1,
        }
        headers = {"Authorization": f"Bearer {self.settings.lmstudio_api_key}"}
        try:
            response = httpx.post(url, json=payload, headers=headers, timeout=20)
            response.raise_for_status()
            choices = response.json().get("choices", [])
            if not choices:
                return self._local_fallback(system_prompt, user_prompt)
            return choices[0]["message"]["content"].strip()
        except Exception:
            return self._local_fallback(system_prompt, user_prompt)

    @staticmethod
    def _local_fallback(system_prompt: str, user_prompt: str) -> str:
        _ = system_prompt
        return (
            "POC fallback answer: model endpoint unavailable. "
            "Based on retrieved context, proceed with enterprise AI guardrails: "
            "secure data boundaries, traceability, evaluation, and phased rollout. "
            f"Question handled: {user_prompt[:180]}"
        )
