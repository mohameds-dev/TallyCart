import os

from .client import LLMClient
from .fallback_client import FallbackLLMClient
from .gemini_client import GeminiClient
from .ollama_client import OllamaClient

_PROVIDERS = {
    'gemini': GeminiClient,
    'ollama': OllamaClient,
    'gemini_then_ollama': lambda: FallbackLLMClient(GeminiClient(), OllamaClient()),
}


def get_llm_client() -> LLMClient:
    provider = os.getenv('LLM_PROVIDER', 'gemini')
    try:
        return _PROVIDERS[provider]()
    except KeyError:
        raise ValueError(f"Unknown LLM_PROVIDER: {provider}")
