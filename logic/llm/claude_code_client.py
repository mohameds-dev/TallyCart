import json
import os
import subprocess

_ANTHROPIC_API_KEY_ENV_VAR = 'ANTHROPIC_API_KEY'


class AnthropicApiKeyDetectedError(Exception):
    pass


class ClaudeCodeClient:
    def __init__(self, binary: str = 'claude', timeout_seconds: float = 120.0):
        self._guard_against_metered_billing()
        self._binary = binary
        self._timeout_seconds = timeout_seconds

    def generate(self, prompt: str) -> str:
        self._guard_against_metered_billing()
        result = subprocess.run(
            [self._binary, '-p', prompt, '--output-format', 'json'],
            capture_output=True,
            text=True,
            timeout=self._timeout_seconds,
        )
        if result.returncode != 0:
            raise RuntimeError(f'claude exited with code {result.returncode}: {result.stderr.strip()}')
        return json.loads(result.stdout)['result'].strip()

    @staticmethod
    def _guard_against_metered_billing() -> None:
        if os.getenv(_ANTHROPIC_API_KEY_ENV_VAR):
            raise AnthropicApiKeyDetectedError(
                f'{_ANTHROPIC_API_KEY_ENV_VAR} is set, which makes Claude Code fall back to metered '
                'API billing instead of the Pro/Max subscription login. Unset it before using ClaudeCodeClient.'
            )
