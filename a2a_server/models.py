"""Request/response models used by the A2A server layer."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class A2AExecuteRequest:
    skill: str
    subject: str
    notes: str
    request_id: str | None = None

    @classmethod
    def from_payload(cls, payload: dict) -> "A2AExecuteRequest":
        skill = str(payload.get("skill", "")).strip()

        input_payload = payload.get("input")
        if isinstance(input_payload, dict):
            subject = str(input_payload.get("subject", "")).strip()
            notes = str(input_payload.get("notes", "")).strip()
        else:
            subject = str(payload.get("subject", "")).strip()
            notes = str(payload.get("notes", "")).strip()

        request_id = payload.get("request_id")
        if request_id is not None:
            request_id = str(request_id)

        return cls(skill=skill, subject=subject, notes=notes, request_id=request_id)
