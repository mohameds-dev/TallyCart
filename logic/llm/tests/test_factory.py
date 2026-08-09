import pytest

from logic.llm.factory import get_llm_client
from logic.llm.fallback_client import FallbackLLMClient
from logic.llm.gemini_client import GeminiClient
from logic.llm.ollama_client import OllamaClient
from logic.llm.claude_code_client import ClaudeCodeClient


def test_get_llm_client_takes_no_env_var_and_returns_gemini_client_by_default(monkeypatch):
    monkeypatch.delenv('LLM_PROVIDER', raising=False)
    monkeypatch.setenv('GEMINI_API_KEY', 'test-key')
    client = get_llm_client()
    assert isinstance(client, GeminiClient)


def test_get_llm_client_takes_gemini_env_var_and_returns_gemini_client(monkeypatch):
    monkeypatch.setenv('LLM_PROVIDER', 'gemini')
    monkeypatch.setenv('GEMINI_API_KEY', 'test-key')
    client = get_llm_client()
    assert isinstance(client, GeminiClient)


def test_get_llm_client_takes_ollama_env_var_and_returns_ollama_client(monkeypatch):
    monkeypatch.setenv('LLM_PROVIDER', 'ollama')
    client = get_llm_client()
    assert isinstance(client, OllamaClient)


def test_get_llm_client_takes_gemini_then_ollama_env_var_and_returns_a_fallback_client(monkeypatch):
    monkeypatch.setenv('LLM_PROVIDER', 'gemini_then_ollama')
    monkeypatch.setenv('GEMINI_API_KEY', 'test-key')
    client = get_llm_client()
    assert isinstance(client, FallbackLLMClient)


def test_get_llm_client_takes_claude_code_env_var_and_returns_claude_code_client(monkeypatch):
    monkeypatch.setenv('LLM_PROVIDER', 'claude_code')
    monkeypatch.delenv('ANTHROPIC_API_KEY', raising=False)
    client = get_llm_client()
    assert isinstance(client, ClaudeCodeClient)


def test_get_llm_client_takes_an_unknown_env_var_and_raises_value_error(monkeypatch):
    monkeypatch.setenv('LLM_PROVIDER', 'nonexistent')
    with pytest.raises(ValueError):
        get_llm_client()
