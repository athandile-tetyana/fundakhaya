"""Thin wrapper around the Google GenAI client."""

from __future__ import annotations

from google import genai


class GemmaClient:
    def __init__(self, *, api_key: str, model_name: str) -> None:
        api_key = api_key.strip()
        if not api_key:
            raise ValueError("An API key is required to create the Gemma client.")

        self._model_name = model_name
        self._client = genai.Client(api_key=api_key)

    def generate_text(self, prompt: str) -> str:
        response = self._client.models.generate_content(
            model=self._model_name,
            contents=prompt,
        )
        text = getattr(response, "text", None)
        if not text:
            raise RuntimeError("The model did not return any text.")
        return text

