import json
import os
import random
import time
from datetime import datetime, timezone
from pathlib import Path

import google.genai as genai
from google.genai import errors

_RETRYABLE_CODES = {429, 500, 502, 503, 504}
_DEFAULT_QUOTA_STATE_PATH = Path(__file__).parent / '.gemini_quota_state.json'


class GeminiQuotaExhaustedError(Exception):
    pass


class GeminiClient:
    def __init__(
        self,
        api_key: str | None = None,
        model: str = 'gemini-flash-latest',
        max_retries: int = 3,
        base_delay_seconds: float = 2.0,
        quota_state_path: str | Path = _DEFAULT_QUOTA_STATE_PATH,
    ):
        self._model = model
        self._client = genai.Client(api_key=api_key or os.getenv('GEMINI_API_KEY'))
        self._max_retries = max_retries
        self._base_delay_seconds = base_delay_seconds
        self._quota_state_path = Path(quota_state_path)

    def generate(self, prompt: str) -> str:
        reset_at = self._read_quota_reset_at()
        if reset_at is not None and time.time() < reset_at:
            reset_at_iso = datetime.fromtimestamp(reset_at, tz=timezone.utc).isoformat()
            raise GeminiQuotaExhaustedError(f'Gemini quota exhausted until {reset_at_iso}')

        attempt = 0
        while True:
            try:
                response = self._client.models.generate_content(model=self._model, contents=prompt)
                return response.text.strip()
            except errors.APIError as e:
                if e.code == 429:
                    self._persist_quota_reset_if_known(e)
                if e.code not in _RETRYABLE_CODES or attempt >= self._max_retries:
                    raise
                delay = min(self._base_delay_seconds * (2 ** attempt), 30) + random.uniform(0, 1)
                time.sleep(delay)
                attempt += 1

    def _read_quota_reset_at(self) -> float | None:
        try:
            with open(self._quota_state_path) as f:
                return json.load(f).get('reset_at')
        except (FileNotFoundError, json.JSONDecodeError):
            return None

    def _persist_quota_reset_if_known(self, error: errors.APIError) -> None:
        retry_delay_seconds = self._extract_retry_delay_seconds(error)
        if retry_delay_seconds is None:
            return
        self._quota_state_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self._quota_state_path, 'w') as f:
            json.dump({'reset_at': time.time() + retry_delay_seconds}, f)

    @staticmethod
    def _extract_retry_delay_seconds(error: errors.APIError) -> float | None:
        details = error.details if isinstance(error.details, dict) else {}
        detail_list = details.get('details') or details.get('error', {}).get('details', [])
        for detail in detail_list:
            if detail.get('@type', '').endswith('RetryInfo'):
                retry_delay = detail.get('retryDelay')
                if retry_delay:
                    return float(retry_delay.rstrip('s'))
        return None
