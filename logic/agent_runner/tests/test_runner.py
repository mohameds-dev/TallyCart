import asyncio
import json
import sys

import pytest

from logic.agent_runner.adapter import ClaudeAgentAdapter
from logic.agent_runner.runner import AsyncAgentRunner
from logic.agent_runner.types import AgentRequest, AgentRunnerError, AgentTimeoutError


class EchoJsonAdapter(ClaudeAgentAdapter):
    """Test adapter that runs a tiny Python one-liner instead of external CLI."""

    def __init__(self, script: str):
        super().__init__(binary=sys.executable)
        self._script = script

    def validate_env(self) -> None:
        return None

    def build_command(self, request: AgentRequest) -> list[str]:
        return [sys.executable, "-c", self._script, request.prompt]


def test_async_runner_executes_subprocess_and_parses_output():
    script = (
        "import json, sys; "
        "print(json.dumps({'result': json.dumps({'echo': sys.argv[1]})}))"
    )
    runner = AsyncAgentRunner(adapter=EchoJsonAdapter(script), max_concurrency=2)

    resp = asyncio.run(runner.run(AgentRequest(prompt="receipt-1")))

    assert resp.parsed_json == {"echo": "receipt-1"}


def test_async_runner_enforces_bounded_concurrency():
    script = (
        "import json, os, sys, time; "
        "time.sleep(0.15); "
        "print(json.dumps({'result': json.dumps({'id': sys.argv[1]})}))"
    )
    runner = AsyncAgentRunner(adapter=EchoJsonAdapter(script), max_concurrency=2)

    active = 0
    peak_active = 0
    original_run = runner._spawn_and_wait

    async def tracked_spawn(request: AgentRequest):
        nonlocal active, peak_active
        active += 1
        peak_active = max(peak_active, active)
        try:
            return await original_run(request)
        finally:
            active -= 1

    runner._spawn_and_wait = tracked_spawn

    requests = [AgentRequest(prompt=f"r-{i}") for i in range(5)]
    results = asyncio.run(runner.run_many(requests))

    assert len(results) == 5
    assert peak_active <= 2
    assert [r.parsed_json["id"] for r in results] == [f"r-{i}" for i in range(5)]


def test_async_runner_raises_timeout_and_kills_process_group(tmp_path):
    pid_file = tmp_path / "child.pid"
    script = (
        f"import os, time; open({str(pid_file)!r}, 'w').write(str(os.getpid())); "
        "time.sleep(10)"
    )
    runner = AsyncAgentRunner(adapter=EchoJsonAdapter(script), max_concurrency=1)

    with pytest.raises(AgentTimeoutError):
        asyncio.run(runner.run(AgentRequest(prompt="slow", timeout_seconds=0.15)))

    assert pid_file.exists()
    pid = int(pid_file.read_text().strip())
    with pytest.raises(ProcessLookupError):
        import os
        os.kill(pid, 0)


def test_async_runner_raises_on_nonzero_exit_code():
    script = "import sys; sys.stderr.write('boom'); sys.exit(2)"
    runner = AsyncAgentRunner(adapter=EchoJsonAdapter(script), max_concurrency=1)

    with pytest.raises(AgentRunnerError, match="boom"):
        asyncio.run(runner.run(AgentRequest(prompt="fail")))
