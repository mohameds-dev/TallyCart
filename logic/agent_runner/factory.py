import os

from logic.agent_runner.adapter import AgentAdapter, AgyAgentAdapter, ClaudeAgentAdapter
from logic.agent_runner.runner import AsyncAgentRunner

_ADAPTERS: dict[str, type[AgentAdapter]] = {
    "claude": ClaudeAgentAdapter,
    "agy": AgyAgentAdapter,
}


def get_agent_adapter(provider: str | None = None) -> AgentAdapter:
    """Resolve an AgentAdapter from explicit provider or AGENT_PROVIDER env var."""
    selected = (provider or os.getenv("AGENT_PROVIDER", "claude")).strip().lower()
    adapter_cls = _ADAPTERS.get(selected)
    if adapter_cls is None:
        raise ValueError(f"Unknown AGENT_PROVIDER: {selected}")
    return adapter_cls()


def get_agent_runner(
    provider: str | None = None,
    max_concurrency: int | None = None,
) -> AsyncAgentRunner:
    """Create a bounded-concurrency AsyncAgentRunner configured from env or args."""
    concurrency = (
        max_concurrency
        if max_concurrency is not None
        else int(os.getenv("AGENT_MAX_CONCURRENCY", "4"))
    )
    return AsyncAgentRunner(adapter=get_agent_adapter(provider), max_concurrency=concurrency)
