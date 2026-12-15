import asyncio
from collections.abc import Sequence
import os
import signal

from logic.agent_runner.adapter import AgentAdapter
from logic.agent_runner.types import AgentRequest, AgentResponse, AgentRunnerError, AgentTimeoutError


def _kill_process_group(pid: int | None) -> None:
    if pid is None:
        return
    try:
        os.killpg(pid, signal.SIGKILL)
    except ProcessLookupError:
        pass


class AsyncAgentRunner:
    """Lightweight bounded-concurrency subprocess runner for CLI agents."""

    def __init__(self, adapter: AgentAdapter, max_concurrency: int = 4):
        if max_concurrency < 1:
            raise ValueError("max_concurrency must be >= 1")
        self.adapter = adapter
        self.max_concurrency = max_concurrency
        self._semaphore = asyncio.Semaphore(max_concurrency)

    async def run(self, request: AgentRequest) -> AgentResponse:
        self.adapter.validate_env()
        async with self._semaphore:
            return await self._spawn_and_wait(request)

    async def run_many(
        self,
        requests: Sequence[AgentRequest],
        return_exceptions: bool = False,
    ) -> list[AgentResponse | BaseException]:
        return list(
            await asyncio.gather(
                *(self.run(req) for req in requests),
                return_exceptions=return_exceptions,
            )
        )

    async def _spawn_and_wait(self, request: AgentRequest) -> AgentResponse:
        cmd = self.adapter.build_command(request)
        cwd = str(request.cwd) if request.cwd is not None else None
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=cwd,
            start_new_session=True,
        )
        try:
            stdout_bytes, stderr_bytes = await asyncio.wait_for(
                proc.communicate(),
                timeout=request.timeout_seconds,
            )
        except asyncio.TimeoutError as exc:
            _kill_process_group(proc.pid)
            await proc.wait()
            raise AgentTimeoutError(
                f"Agent CLI timed out after {request.timeout_seconds}s"
            ) from exc
        except asyncio.CancelledError:
            _kill_process_group(proc.pid)
            await proc.wait()
            raise

        stdout_text = stdout_bytes.decode("utf-8", errors="replace")
        stderr_text = stderr_bytes.decode("utf-8", errors="replace")
        if proc.returncode != 0:
            raise AgentRunnerError(
                f"Agent CLI exited with code {proc.returncode}: {stderr_text.strip() or stdout_text.strip()}"
            )
        return self.adapter.parse_output(stdout_text)
