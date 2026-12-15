import json
import os
import re
from typing import Protocol

from logic.agent_runner.types import AgentRequest, AgentResponse, AnthropicApiKeyDetectedError

_ANTHROPIC_API_KEY_ENV_VAR = "ANTHROPIC_API_KEY"
_JSON_FENCE_RE = re.compile(r"```json\n(.*)\n```", re.DOTALL)


class AgentAdapter(Protocol):
    """Interface for translating AgentRequest into a CLI command and parsing its output."""

    def validate_env(self) -> None:
        ...

    def build_command(self, request: AgentRequest) -> list[str]:
        ...

    def parse_output(self, stdout: str) -> AgentResponse:
        ...


def _extract_dict_from_text(text: str) -> dict | None:
    stripped = text.strip()
    if not stripped:
        return None
    match = _JSON_FENCE_RE.search(stripped)
    candidate = match.group(1) if match else stripped
    try:
        parsed = json.loads(candidate)
        return parsed if isinstance(parsed, dict) else None
    except json.JSONDecodeError:
        return None


def _parse_cli_json_envelope(stdout: str) -> AgentResponse:
    stripped = stdout.strip()
    if not stripped:
        return AgentResponse(raw_output=stdout, parsed_json=None)

    try:
        envelope = json.loads(stripped)
    except json.JSONDecodeError:
        return AgentResponse(raw_output=stdout, parsed_json=_extract_dict_from_text(stripped))

    if not isinstance(envelope, dict):
        return AgentResponse(raw_output=stdout, parsed_json=None)

    if isinstance(envelope.get("structured_output"), dict):
        return AgentResponse(raw_output=stdout, parsed_json=envelope["structured_output"])

    if "result" in envelope:
        result_value = envelope["result"]
        if isinstance(result_value, dict):
            return AgentResponse(raw_output=stdout, parsed_json=result_value)
        if isinstance(result_value, str):
            return AgentResponse(raw_output=stdout, parsed_json=_extract_dict_from_text(result_value))
        return AgentResponse(raw_output=stdout, parsed_json=None)

    return AgentResponse(raw_output=stdout, parsed_json=envelope)


class _BaseCliAgentAdapter:
    """Shared CLI print-mode command builder and JSON output parser."""

    def __init__(self, binary: str, default_args: tuple[str, ...] = ()):
        self._binary = binary
        self._default_args = default_args

    def validate_env(self) -> None:
        return None

    def build_command(self, request: AgentRequest) -> list[str]:
        cmd = [self._binary, "-p", request.prompt, "--output-format", "json"]
        if request.json_schema is not None:
            cmd.extend(["--json-schema", json.dumps(request.json_schema)])
        cmd.extend(self._default_args)
        cmd.extend(request.extra_args)
        return cmd

    def parse_output(self, stdout: str) -> AgentResponse:
        return _parse_cli_json_envelope(stdout)


class ClaudeAgentAdapter(_BaseCliAgentAdapter):
    """Adapter for the `claude` CLI in non-interactive print mode."""

    def __init__(
        self,
        binary: str = "claude",
        default_args: tuple[str, ...] = ("--permission-mode", "bypassPermissions"),
    ):
        super().__init__(binary=binary, default_args=default_args)

    def validate_env(self) -> None:
        if os.getenv(_ANTHROPIC_API_KEY_ENV_VAR):
            raise AnthropicApiKeyDetectedError(
                f"{_ANTHROPIC_API_KEY_ENV_VAR} is set, which makes Claude Code fall back to metered "
                "API billing instead of the Pro/Max subscription login."
            )


class AgyAgentAdapter(_BaseCliAgentAdapter):
    """Adapter for the `agy` CLI in non-interactive print mode."""

    def __init__(
        self,
        binary: str = "agy",
        default_args: tuple[str, ...] = ("--mode", "auto"),
    ):
        super().__init__(binary=binary, default_args=default_args)
