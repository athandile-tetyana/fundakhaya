"""A2A execution layer that reuses the core learning services."""

from __future__ import annotations

from fundakhaya.learning_service import LearningService
from fundakhaya.models import (
    DIFFICULTY_OPTIONS,
    LEARNING_MODE_OPTIONS,
    LearningRequest,
    StudyPackRequest,
    SUBJECT_OPTIONS,
)

from .models import A2AExecuteRequest, A2AValidationError


class A2AExecutionError(ValueError):
    """Represents a request-level execution error for A2A calls."""


class A2AGenerationError(RuntimeError):
    """Represents a generation failure inside the study pipeline."""


class A2AExecutor:
    _SUPPORTED_SKILLS = (
        "explain_notes",
        "summarize_notes",
        "generate_quiz",
        "generate_flashcards",
        "generate_learning_mode",
    )

    def __init__(self, study_pack_service, learning_service: LearningService | None = None) -> None:
        self._study_pack_service = study_pack_service
        self._learning_service = learning_service

    @property
    def supported_skills(self) -> tuple[str, ...]:
        return self._SUPPORTED_SKILLS

    def execute(self, request: A2AExecuteRequest) -> dict:
        request.validate(
            supported_subjects=SUBJECT_OPTIONS,
            supported_modes=LEARNING_MODE_OPTIONS,
            supported_difficulties=DIFFICULTY_OPTIONS,
        )
        skill = request.skill

        if skill not in self._SUPPORTED_SKILLS:
            raise A2AValidationError("unsupported_skill", f"Unsupported skill: {skill}")

        if skill == "generate_learning_mode":
            if self._learning_service is None:
                raise A2AGenerationError("Learning service is not configured.")
            try:
                learning_response = self._learning_service.generate_learning_response(
                    LearningRequest(
                        mode=request.mode or "",
                        subject=request.subject,
                        difficulty=request.difficulty or "",
                        input_text=request.notes,
                    )
                )
            except ValueError as exc:
                raise A2AValidationError("invalid_request", str(exc)) from exc
            except Exception as exc:
                raise A2AGenerationError("Failed to generate learning response.") from exc

            result = {
                "mode": learning_response.mode,
                "subject": learning_response.subject,
                "difficulty": learning_response.difficulty,
                "headline": learning_response.headline,
                "sections": [
                    {"title": section.title, "content": section.content}
                    for section in learning_response.sections
                ],
            }
            response = {"status": "success", "skill": skill, "result": result}
            if request.request_id:
                response["request_id"] = request.request_id
            return response

        try:
            study_pack = self._study_pack_service.generate_study_pack(
                StudyPackRequest(subject=request.subject, notes=request.notes)
            )
        except ValueError as exc:
            raise A2AValidationError("invalid_request", str(exc)) from exc
        except Exception as exc:
            raise A2AGenerationError("Failed to generate study pack content.") from exc

        if skill == "explain_notes":
            result = {"explanation": study_pack.explanation}
        elif skill == "summarize_notes":
            result = {"summary": study_pack.summary}
        elif skill == "generate_quiz":
            result = {"quiz_questions": study_pack.quiz_questions}
        else:
            result = {"flashcards": study_pack.flashcards}

        response = {"status": "success", "skill": skill, "result": result}
        if request.request_id:
            response["request_id"] = request.request_id
        return response
