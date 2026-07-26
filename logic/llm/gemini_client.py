import os
import random
import time

import google.genai as genai
from google.genai import errors

_RETRYABLE_CODES = {429, 500, 502, 503, 504}


class GeminiClient:
    def __init__(
        self,
        api_key: str | None = None,
        model: str = 'gemini-flash-latest',
        max_retries: int = 5,
        base_delay_seconds: float = 2.0,
    ):
        self._model = model
        self._client = genai.Client(api_key=api_key or os.getenv('GEMINI_API_KEY'))
        self._max_retries = max_retries
        self._base_delay_seconds = base_delay_seconds

    def generate(self, prompt: str) -> str:
        attempt = 0
        while True:
            try:
                response = self._client.models.generate_content(model=self._model, contents=prompt)
                return response.text.strip()
            except errors.APIError as e:
                if e.code not in _RETRYABLE_CODES or attempt >= self._max_retries:
                    raise
                delay = min(self._base_delay_seconds * (2 ** attempt), 30) + random.uniform(0, 1)
                time.sleep(delay)
                attempt += 1
