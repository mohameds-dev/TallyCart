import os

import google.genai as genai


class GeminiClient:
    def __init__(self, api_key: str | None = None, model: str = 'gemini-2.5-flash'):
        self._model = model
        self._client = genai.Client(api_key=api_key or os.getenv('GEMINI_API_KEY'))

    def generate(self, prompt: str) -> str:
        response = self._client.models.generate_content(model=self._model, contents=prompt)
        return response.text.strip()
