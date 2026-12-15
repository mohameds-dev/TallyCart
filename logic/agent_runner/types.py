from dataclasses import dataclass, field
from pathlib import Path


class AgentRunnerError(Exception):
    """Base error raised when an agent CLI invocation fails."""


class AgentTimeoutError(AgentRunnerError):
    """Raised when an agent CLI invocation exceeds its timeout."""


class AnthropicApiKeyDetectedError(AgentRunnerError):
    """Raised when ANTHROPIC_API_KEY is set and would trigger metered billing."""


@dataclass(frozen=True)
class AgentRequest:
    """Parameters for a single non-interactive CLI agent execution."""

    prompt: str
    json_schema: dict | None = None
    cwd: Path | str | None = None
    timeout_seconds: float = 120.0
    extra_args: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class AgentResponse:
    """Captured stdout and optionally parsed JSON payload from an agent run."""

    raw_output: str
    parsed_json: dict | None = None
