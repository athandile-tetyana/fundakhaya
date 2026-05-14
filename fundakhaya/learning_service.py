"""Learning service layer for multi-mode tutoring support."""

from __future__ import annotations

import logging

from .models import (
    DIFFICULTY_OPTIONS,
    LEARNING_MODE_OPTIONS,
    SUBJECT_OPTIONS,
    LearningRequest,
    LearningResponse,
    LearningSection,
    StudyPackRequest,
)
from .prompt_builder import LEARNING_TASKS_BY_MODE, MODE_HEADLINES, build_learning_prompt
from .study_pack_service import StudyPackService

MIN_INPUT_CHARACTERS = 15
LOGGER = logging.getLogger(__name__)


class LearningValidationError(ValueError):
    """Represents invalid user input for learning mode generation."""


class LearningService:
    def __init__(self, client, study_pack_service: StudyPackService | None = None) -> None:
        self._client = client
        self._study_pack_service = study_pack_service or StudyPackService(client)

    def generate_learning_response(self, request: LearningRequest) -> LearningResponse:
        normalized_request = self._normalize_and_validate(request)

        if normalized_request.mode == "study_pack":
            study_pack = self._study_pack_service.generate_study_pack(
                StudyPackRequest(
                    subject=normalized_request.subject,
                    notes=normalized_request.input_text,
                )
            )
            sections = (
                LearningSection(title="Simple Explanation", content=study_pack.explanation),
                LearningSection(title="Summary", content=study_pack.summary),
                LearningSection(title="Quiz Questions", content=study_pack.quiz_questions),
                LearningSection(title="Flashcards", content=study_pack.flashcards),
            )
        else:
            sections = []
            for task in LEARNING_TASKS_BY_MODE[normalized_request.mode]:
                try:
                    prompt = build_learning_prompt(normalized_request, task)
                    response_text = self._client.generate_text(prompt).strip()
                    sections.append(LearningSection(title=task.title, content=response_text))
                except Exception:
                    LOGGER.exception(
                        "Learning task generation failed. mode=%s subject=%s difficulty=%s section=%s",
                        normalized_request.mode,
                        normalized_request.subject,
                        normalized_request.difficulty,
                        task.title,
                    )
                    raise
            sections = tuple(sections)

        return LearningResponse(
            mode=normalized_request.mode,
            subject=normalized_request.subject,
            difficulty=normalized_request.difficulty,
            headline=MODE_HEADLINES[normalized_request.mode],
            sections=sections,
        )

    def _normalize_and_validate(self, request: LearningRequest) -> LearningRequest:
        mode = request.mode.strip()
        subject = request.subject.strip()
        difficulty = request.difficulty.strip()
        input_text = request.input_text.strip()

        if not mode:
            raise LearningValidationError("Learning mode is required.")
        if mode not in LEARNING_MODE_OPTIONS:
            raise LearningValidationError(
                f"Invalid learning mode: {mode}."
            )
        if not subject:
            raise LearningValidationError("Subject is required.")
        if subject not in SUBJECT_OPTIONS:
            raise LearningValidationError(
                f"Invalid subject: {subject}."
            )
        if not difficulty:
            raise LearningValidationError("Difficulty is required.")
        if difficulty not in DIFFICULTY_OPTIONS:
            raise LearningValidationError(
                f"Invalid difficulty: {difficulty}."
            )
        if not input_text:
            raise LearningValidationError("Input text is required.")
        if len(input_text) < MIN_INPUT_CHARACTERS:
            raise LearningValidationError(
                f"Input text must be at least {MIN_INPUT_CHARACTERS} characters long."
            )

        return LearningRequest(
            mode=mode,
            subject=subject,
            difficulty=difficulty,
            input_text=input_text,
        )
