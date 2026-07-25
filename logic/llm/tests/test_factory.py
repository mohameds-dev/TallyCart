import pytest

from logic.llm.factory import get_llm_client
from logic.llm.gemini_client import GeminiClient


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


def test_get_llm_client_takes_an_unknown_env_var_and_raises_value_error(monkeypatch):
    monkeypatch.setenv('LLM_PROVIDER', 'nonexistent')
    with pytest.raises(ValueError):
        get_llm_client()
