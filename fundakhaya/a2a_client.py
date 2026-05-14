"""HTTP client for calling the FundaKhaya A2A server."""

from __future__ import annotations

import json
import socket
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from .models import LearningRequest, LearningResponse, LearningSection, StudyPackResponse

A2A_TIMEOUT_SECONDS = 30


class A2AClientError(RuntimeError):
    """Base exception for client-safe A2A errors."""


class A2AServerUnavailableError(A2AClientError):
    """Raised when the A2A server cannot be reached."""


class A2AResponseError(A2AClientError):
    """Raised when the A2A server returns a structured error response."""


def _extract_error_message(payload: dict | None, fallback: str) -> str:
    if isinstance(payload, dict):
        error_payload = payload.get("error")
        if isinstance(error_payload, dict):
            message = str(error_payload.get("message", "")).strip()
            if message:
                return message
    return fallback


class A2AClient:
    def __init__(self, endpoint_url: str, timeout_seconds: int = A2A_TIMEOUT_SECONDS) -> None:
        self._endpoint_url = endpoint_url.strip()
        self._timeout_seconds = timeout_seconds

    def execute_skill(self, skill: str, subject: str, notes: str) -> dict:
        payload = {
            "skill": skill,
            "input": {"subject": subject, "notes": notes},
        }

        try:
            response_payload = self._post_json(payload)
        except A2AServerUnavailableError:
            raise
        except A2AClientError:
            raise
        except Exception as exc:
            raise A2AClientError("Failed to call A2A backend.") from exc

        status = response_payload.get("status")
        if status == "success":
            result = response_payload.get("result")
            if not isinstance(result, dict):
                raise A2AResponseError("A2A backend returned an invalid success response.")
            return result

        message = _extract_error_message(
            response_payload,
            "A2A backend returned an unexpected error.",
        )
        raise A2AResponseError(message)

    def execute_learning_mode(
        self,
        mode: str,
        subject: str,
        difficulty: str,
        input_text: str,
    ) -> dict:
        payload = {
            "skill": "generate_learning_mode",
            "input": {
                "mode": mode,
                "subject": subject,
                "difficulty": difficulty,
                "notes": input_text,
            },
        }

        try:
            response_payload = self._post_json(payload)
        except A2AServerUnavailableError:
            raise
        except A2AClientError:
            raise
        except Exception as exc:
            raise A2AClientError("Failed to call A2A backend.") from exc

        status = response_payload.get("status")
        if status == "success":
            result = response_payload.get("result")
            if not isinstance(result, dict):
                raise A2AResponseError("A2A backend returned an invalid learning response.")
            return result

        message = _extract_error_message(
            response_payload,
            "A2A backend returned an unexpected error.",
        )
        raise A2AResponseError(message)

    def explain_notes(self, subject: str, notes: str) -> str:
        result = self.execute_skill("explain_notes", subject, notes)
        explanation = str(result.get("explanation", "")).strip()
        if not explanation:
            raise A2AResponseError("A2A backend returned no explanation.")
        return explanation

    def summarize_notes(self, subject: str, notes: str) -> str:
        result = self.execute_skill("summarize_notes", subject, notes)
        summary = str(result.get("summary", "")).strip()
        if not summary:
            raise A2AResponseError("A2A backend returned no summary.")
        return summary

    def generate_quiz(self, subject: str, notes: str) -> str:
        result = self.execute_skill("generate_quiz", subject, notes)
        quiz_questions = str(result.get("quiz_questions", "")).strip()
        if not quiz_questions:
            raise A2AResponseError("A2A backend returned no quiz questions.")
        return quiz_questions

    def generate_flashcards(self, subject: str, notes: str) -> str:
        result = self.execute_skill("generate_flashcards", subject, notes)
        flashcards = str(result.get("flashcards", "")).strip()
        if not flashcards:
            raise A2AResponseError("A2A backend returned no flashcards.")
        return flashcards

    def generate_study_pack(self, subject: str, notes: str) -> StudyPackResponse:
        return StudyPackResponse(
            explanation=self.explain_notes(subject, notes),
            summary=self.summarize_notes(subject, notes),
            quiz_questions=self.generate_quiz(subject, notes),
            flashcards=self.generate_flashcards(subject, notes),
        )

    def generate_learning_response(self, request: LearningRequest) -> LearningResponse:
        result = self.execute_learning_mode(
            mode=request.mode,
            subject=request.subject,
            difficulty=request.difficulty,
            input_text=request.input_text,
        )
        sections_payload = result.get("sections")
        if not isinstance(sections_payload, list):
            raise A2AResponseError("A2A backend returned invalid learning sections.")

        sections = []
        for section in sections_payload:
            if not isinstance(section, dict):
                raise A2AResponseError("A2A backend returned malformed section data.")
            title = str(section.get("title", "")).strip()
            content = str(section.get("content", "")).strip()
            if not title or not content:
                raise A2AResponseError("A2A backend returned incomplete section content.")
            sections.append(LearningSection(title=title, content=content))

        if not sections:
            raise A2AResponseError("A2A backend returned no learning sections.")

        headline = str(result.get("headline", "")).strip() or "Learning Response"

        return LearningResponse(
            mode=str(result.get("mode", request.mode)).strip() or request.mode,
            subject=str(result.get("subject", request.subject)).strip() or request.subject,
            difficulty=str(result.get("difficulty", request.difficulty)).strip() or request.difficulty,
            headline=headline,
            sections=tuple(sections),
        )

    def _post_json(self, payload: dict) -> dict:
        request = Request(
            self._endpoint_url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urlopen(request, timeout=self._timeout_seconds) as response:
                raw_body = response.read().decode("utf-8")
        except HTTPError as exc:
            response_payload = self._try_parse_http_error(exc)
            message = _extract_error_message(
                response_payload,
                "A2A backend returned an HTTP error.",
            )
            raise A2AResponseError(message) from exc
        except (URLError, TimeoutError, socket.timeout, ConnectionError) as exc:
            raise A2AServerUnavailableError(
                f"Could not reach A2A backend at {self._endpoint_url}."
            ) from exc

        try:
            payload_obj = json.loads(raw_body)
        except json.JSONDecodeError as exc:
            raise A2AResponseError("A2A backend returned invalid JSON.") from exc

        if not isinstance(payload_obj, dict):
            raise A2AResponseError("A2A backend returned an invalid payload.")

        return payload_obj

    def _try_parse_http_error(self, error: HTTPError) -> dict | None:
        try:
            body = error.read().decode("utf-8")
        except Exception:
            return None

        try:
            payload = json.loads(body)
        except json.JSONDecodeError:
            return None

        if isinstance(payload, dict):
            return payload
        return None
