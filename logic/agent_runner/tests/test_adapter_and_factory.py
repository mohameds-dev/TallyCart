import json

import pytest

from logic.agent_runner.adapter import AgyAgentAdapter, ClaudeAgentAdapter
from logic.agent_runner.factory import get_agent_adapter, get_agent_runner
from logic.agent_runner.types import AgentRequest, AnthropicApiKeyDetectedError


def test_claude_adapter_raises_when_anthropic_api_key_is_set(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test")
    adapter = ClaudeAgentAdapter()
    with pytest.raises(AnthropicApiKeyDetectedError):
        adapter.validate_env()


def test_claude_adapter_builds_command_with_prompt_json_format_and_schema(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    adapter = ClaudeAgentAdapter(binary="claude")
    schema = {"type": "object", "properties": {"store_name": {"type": "string"}}}
    req = AgentRequest(prompt="Analyze receipt", json_schema=schema)

    cmd = adapter.build_command(req)

    assert cmd[:4] == ["claude", "-p", "Analyze receipt", "--output-format"]
    assert "json" in cmd
    assert "--json-schema" in cmd
    assert json.loads(cmd[cmd.index("--json-schema") + 1]) == schema


def test_claude_adapter_parses_structured_output_from_json_envelope():
    adapter = ClaudeAgentAdapter()
    stdout = json.dumps({
        "type": "result",
        "result": "",
        "structured_output": {"store_name": "Aldi", "items": []},
    })

    response = adapter.parse_output(stdout)

    assert response.parsed_json == {"store_name": "Aldi", "items": []}


def test_claude_adapter_parses_fenced_json_inside_result_string():
    adapter = ClaudeAgentAdapter()
    stdout = json.dumps({
        "result": "```json\n{\"store_name\": \"Costco\", \"items\": []}\n```",
    })

    response = adapter.parse_output(stdout)

    assert response.parsed_json == {"store_name": "Costco", "items": []}


def test_agy_adapter_builds_command_with_prompt_json_format_and_schema():
    adapter = AgyAgentAdapter(binary="agy")
    schema = {"type": "object", "properties": {"store_name": {"type": "string"}}}
    req = AgentRequest(prompt="Analyze receipt", json_schema=schema)

    cmd = adapter.build_command(req)

    assert cmd[:4] == ["agy", "-p", "Analyze receipt", "--output-format"]
    assert "json" in cmd
    assert "--json-schema" in cmd
    assert json.loads(cmd[cmd.index("--json-schema") + 1]) == schema


def test_agy_adapter_parses_json_result():
    adapter = AgyAgentAdapter()
    stdout = json.dumps({"result": "{\"store_name\": \"Target\", \"items\": []}"})

    response = adapter.parse_output(stdout)

    assert response.parsed_json == {"store_name": "Target", "items": []}


def test_factory_returns_expected_adapter_and_runner_from_env(monkeypatch):
    monkeypatch.setenv("AGENT_PROVIDER", "agy")
    monkeypatch.setenv("AGENT_MAX_CONCURRENCY", "3")

    adapter = get_agent_adapter()
    runner = get_agent_runner()

    assert isinstance(adapter, AgyAgentAdapter)
    assert isinstance(runner.adapter, AgyAgentAdapter)
    assert runner.max_concurrency == 3


def test_factory_raises_for_unknown_provider(monkeypatch):
    monkeypatch.setenv("AGENT_PROVIDER", "unknown_cli")
    with pytest.raises(ValueError, match="Unknown AGENT_PROVIDER"):
        get_agent_adapter()
