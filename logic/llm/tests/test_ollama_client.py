from unittest.mock import MagicMock, patch

from logic.llm.ollama_client import OllamaClient


def test_generate_takes_a_prompt_and_returns_the_stripped_response_text():
    fake_result = MagicMock(response='  {"a": 1}  \n')
    fake_client = MagicMock()
    fake_client.generate.return_value = fake_result
    with patch('logic.llm.ollama_client.ollama.Client', return_value=fake_client):
        client = OllamaClient(model='qwen2.5:7b', host='http://localhost:11434')
        result = client.generate('some prompt')
    assert result == '{"a": 1}'


def test_generate_takes_a_prompt_and_calls_generate_with_the_configured_model_and_prompt():
    fake_result = MagicMock(response='ok')
    fake_client = MagicMock()
    fake_client.generate.return_value = fake_result
    with patch('logic.llm.ollama_client.ollama.Client', return_value=fake_client):
        client = OllamaClient(model='qwen2.5:7b', host='http://localhost:11434')
        client.generate('some prompt')
    fake_client.generate.assert_called_once_with(model='qwen2.5:7b', prompt='some prompt')


def test_init_takes_no_model_or_host_and_reads_them_from_env_vars(monkeypatch):
    monkeypatch.setenv('OLLAMA_MODEL', 'qwen2.5:7b')
    monkeypatch.setenv('OLLAMA_HOST', 'http://ollama.local:11434')
    with patch('logic.llm.ollama_client.ollama.Client') as mock_client_cls:
        OllamaClient()
    mock_client_cls.assert_called_once_with(host='http://ollama.local:11434')


def test_init_takes_no_env_vars_and_defaults_to_qwen_and_localhost(monkeypatch):
    monkeypatch.delenv('OLLAMA_MODEL', raising=False)
    monkeypatch.delenv('OLLAMA_HOST', raising=False)
    fake_result = MagicMock(response='ok')
    fake_client = MagicMock()
    fake_client.generate.return_value = fake_result
    with patch('logic.llm.ollama_client.ollama.Client', return_value=fake_client) as mock_client_cls:
        client = OllamaClient()
        client.generate('prompt')
    mock_client_cls.assert_called_once_with(host='http://localhost:11434')
    fake_client.generate.assert_called_once_with(model='qwen2.5:7b', prompt='prompt')


def test_init_takes_an_explicit_model_and_host_and_does_not_use_env_vars(monkeypatch):
    monkeypatch.setenv('OLLAMA_MODEL', 'env-model')
    monkeypatch.setenv('OLLAMA_HOST', 'http://env-host:11434')
    with patch('logic.llm.ollama_client.ollama.Client') as mock_client_cls:
        OllamaClient(model='explicit-model', host='http://explicit-host:11434')
    mock_client_cls.assert_called_once_with(host='http://explicit-host:11434')
