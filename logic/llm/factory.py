import os

from .client import LLMClient
from .gemini_client import GeminiClient


def get_llm_client() -> LLMClient:
    provider = os.getenv('LLM_PROVIDER', 'gemini')
    if provider == 'gemini':
        return GeminiClient()
    raise ValueError(f"Unknown LLM_PROVIDER: {provider}")
