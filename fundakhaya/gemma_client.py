"""Thin wrapper around the Google GenAI client."""

from __future__ import annotations

import logging

from google import genai

from .security_utils import sanitize_error_message

LOGGER = logging.getLogger(__name__)


def _extract_text(response: object) -> str:
    """Best-effort extraction of text from Google GenAI responses."""

    quick_text_error: Exception | None = None

    try:
        quick_text = getattr(response, "text", None)
        if isinstance(quick_text, str) and quick_text.strip():
            return quick_text.strip()
    except Exception as exc:  # pragma: no cover - depends on SDK behavior
        quick_text_error = exc

    candidates = getattr(response, "candidates", None)
    if isinstance(candidates, list):
        chunks: list[str] = []
        for candidate in candidates:
            content = getattr(candidate, "content", None)
            parts = getattr(content, "parts", None)
            if isinstance(parts, list):
                for part in parts:
                    text = getattr(part, "text", None)
                    if isinstance(text, str) and text.strip():
                        chunks.append(text.strip())
        if chunks:
            return "\n\n".join(chunks)

    if quick_text_error is not None:
        raise RuntimeError(
            "Model response did not expose text content via response.text or candidate parts."
        ) from quick_text_error

    raise RuntimeError("Model response did not include any text content.")


class GemmaClient:
    def __init__(self, *, api_key: str, model_name: str) -> None:
        api_key = api_key.strip()
        if not api_key:
            raise ValueError("An API key is required to create the Gemma client.")

        self._model_name = model_name
        self._api_key = api_key  # Store for sanitization purposes
        self._client = genai.Client(api_key=api_key)

    def generate_text(self, prompt: str) -> str:
        try:
            response = self._client.models.generate_content(
                model=self._model_name,
                contents=prompt,
            )
            return _extract_text(response)
        except Exception as exc:
            # Sanitize error message to prevent API key exposure
            sanitized_msg = sanitize_error_message(exc, self._api_key)
            LOGGER.exception(
                "Gemma generation failed. model=%s prompt_chars=%s error_type=%s sanitized_error=%s",
                self._model_name,
                len(prompt),
                type(exc).__name__,
                sanitized_msg,
            )
            raise
