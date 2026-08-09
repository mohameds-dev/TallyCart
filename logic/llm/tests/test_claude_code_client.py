import json
import subprocess
from unittest.mock import patch

import pytest

from logic.llm.claude_code_client import AnthropicApiKeyDetectedError, ClaudeCodeClient


def test_init_raises_when_the_anthropic_api_key_env_var_is_set(monkeypatch):
    monkeypatch.setenv('ANTHROPIC_API_KEY', 'sk-ant-test')
    with pytest.raises(AnthropicApiKeyDetectedError):
        ClaudeCodeClient()


def test_init_does_not_raise_when_the_anthropic_api_key_env_var_is_unset(monkeypatch):
    monkeypatch.delenv('ANTHROPIC_API_KEY', raising=False)
    ClaudeCodeClient()


def test_generate_raises_when_the_anthropic_api_key_env_var_is_set_after_construction(monkeypatch):
    monkeypatch.delenv('ANTHROPIC_API_KEY', raising=False)
    client = ClaudeCodeClient()
    monkeypatch.setenv('ANTHROPIC_API_KEY', 'sk-ant-test')
    with pytest.raises(AnthropicApiKeyDetectedError):
        client.generate('some prompt')


def test_generate_takes_a_prompt_and_returns_the_stripped_response_text(monkeypatch):
    monkeypatch.delenv('ANTHROPIC_API_KEY', raising=False)
    fake_result = subprocess.CompletedProcess(args=[], returncode=0, stdout=json.dumps({'result': ' ok \n'}), stderr='')
    with patch('logic.llm.claude_code_client.subprocess.run', return_value=fake_result):
        client = ClaudeCodeClient()
        result = client.generate('some prompt')
    assert result == 'ok'


def test_generate_calls_the_claude_binary_with_the_prompt_and_json_output_format(monkeypatch):
    monkeypatch.delenv('ANTHROPIC_API_KEY', raising=False)
    fake_result = subprocess.CompletedProcess(args=[], returncode=0, stdout=json.dumps({'result': 'ok'}), stderr='')
    with patch('logic.llm.claude_code_client.subprocess.run', return_value=fake_result) as mock_run:
        client = ClaudeCodeClient(binary='claude')
        client.generate('some prompt')
    mock_run.assert_called_once_with(
        ['claude', '-p', 'some prompt', '--output-format', 'json'],
        capture_output=True,
        text=True,
        timeout=120.0,
    )


def test_generate_raises_when_the_claude_binary_exits_non_zero(monkeypatch):
    monkeypatch.delenv('ANTHROPIC_API_KEY', raising=False)
    fake_result = subprocess.CompletedProcess(args=[], returncode=1, stdout='', stderr='not logged in')
    with patch('logic.llm.claude_code_client.subprocess.run', return_value=fake_result):
        client = ClaudeCodeClient()
        with pytest.raises(RuntimeError):
            client.generate('some prompt')
