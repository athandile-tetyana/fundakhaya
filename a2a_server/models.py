"""Request/response models used by the A2A server layer."""

from __future__ import annotations

from dataclasses import dataclass

MIN_NOTES_LENGTH = 15


class A2AValidationError(ValueError):
    """Represents a structured validation failure for A2A calls."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


def _clean_text(value: object) -> str:
    if value is None:
        return ""
    return str(value).strip()


@dataclass(frozen=True)
class A2AExecuteRequest:
    skill: str
    subject: str
    notes: str
    request_id: str | None = None

    @classmethod
    def from_payload(cls, payload: dict) -> "A2AExecuteRequest":
        if not isinstance(payload, dict):
            raise A2AValidationError(
                "invalid_payload_shape", "JSON request body must be an object."
            )

        skill = _clean_text(payload.get("skill"))

        input_payload = payload.get("input")
        if input_payload is not None:
            if not isinstance(input_payload, dict):
                raise A2AValidationError(
                    "invalid_payload_shape",
                    "The 'input' field must be an object when provided.",
                )
            subject = _clean_text(input_payload.get("subject"))
            notes = _clean_text(input_payload.get("notes"))
        else:
            subject = _clean_text(payload.get("subject"))
            notes = _clean_text(payload.get("notes"))

        request_id = payload.get("request_id")
        if request_id is not None:
            request_id = _clean_text(request_id) or None

        return cls(skill=skill, subject=subject, notes=notes, request_id=request_id)

    def validate(self) -> None:
        skill = self.skill.strip()
        subject = self.subject.strip()
        notes = self.notes.strip()

        if not skill:
            raise A2AValidationError("missing_skill", "Skill is required.")
        if not subject:
            raise A2AValidationError("missing_subject", "Subject is required.")
        if not notes:
            raise A2AValidationError("missing_notes", "Notes are required.")
        if len(notes) < MIN_NOTES_LENGTH:
            raise A2AValidationError(
                "notes_too_short",
                f"Notes must be at least {MIN_NOTES_LENGTH} characters long.",
            )

