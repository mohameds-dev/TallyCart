from .client import LLMClient


class FallbackLLMClient:
    def __init__(self, primary: LLMClient, fallback: LLMClient):
        self._primary = primary
        self._fallback = fallback

    def generate(self, prompt: str) -> str:
        try:
            return self._primary.generate(prompt)
        except Exception:
            return self._fallback.generate(prompt)
