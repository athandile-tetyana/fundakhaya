"""A2A execution layer that reuses the core study-pack service."""

from __future__ import annotations

from fundakhaya.models import StudyPackRequest

from .models import A2AExecuteRequest, A2AValidationError


class A2AExecutionError(ValueError):
    """Represents a request-level execution error for A2A calls."""


class A2AGenerationError(RuntimeError):
    """Represents a generation failure inside the study-pack pipeline."""


class A2AExecutor:
    _SUPPORTED_SKILLS = (
        "explain_notes",
        "summarize_notes",
        "generate_quiz",
        "generate_flashcards",
    )

    def __init__(self, study_pack_service) -> None:
        self._study_pack_service = study_pack_service

    @property
    def supported_skills(self) -> tuple[str, ...]:
        return self._SUPPORTED_SKILLS

    def execute(self, request: A2AExecuteRequest) -> dict:
        request.validate()
        skill = request.skill

        if skill not in self._SUPPORTED_SKILLS:
            raise A2AValidationError("unsupported_skill", f"Unsupported skill: {skill}")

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

