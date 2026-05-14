"""Service layer for study-pack generation."""

from __future__ import annotations

from .models import StudyPackRequest, StudyPackResponse
from .prompt_builder import STUDY_PACK_TASKS, build_prompt


class StudyPackService:
    def __init__(self, client, tasks=STUDY_PACK_TASKS) -> None:
        self._client = client
        self._tasks = tasks

    def generate_study_pack(self, request: StudyPackRequest) -> StudyPackResponse:
        subject = request.subject.strip()
        notes = request.notes.strip()

        if not subject:
            raise ValueError("Subject is required.")
        if not notes:
            raise ValueError("Notes are required.")

        normalized_request = StudyPackRequest(subject=subject, notes=notes)
        results = {}

        for task in self._tasks:
            prompt = build_prompt(normalized_request, task)
            results[task.response_key] = self._client.generate_text(prompt).strip()

        return StudyPackResponse(
            explanation=results["explanation"],
            summary=results["summary"],
            quiz_questions=results["quiz_questions"],
            flashcards=results["flashcards"],
        )

