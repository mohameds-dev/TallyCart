import os

import ollama


class OllamaClient:
    def __init__(self, model: str | None = None, host: str | None = None):
        self._model = model or os.getenv('OLLAMA_MODEL', 'qwen2.5:7b')
        self._client = ollama.Client(host=host or os.getenv('OLLAMA_HOST', 'http://localhost:11434'))

    def generate(self, prompt: str) -> str:
        result = self._client.generate(model=self._model, prompt=prompt)
        return result.response.strip()
