"""A2A execution layer that reuses the core study-pack service."""

from __future__ import annotations

from fundakhanya.models import StudyPackRequest

from .models import A2AExecuteRequest


class A2AExecutionError(ValueError):
    """Represents a request-level execution error for A2A calls."""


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
        skill = request.skill.strip()
        if not skill:
            raise A2AExecutionError("Skill is required.")
        if skill not in self._SUPPORTED_SKILLS:
            raise A2AExecutionError(f"Unsupported skill: {skill}")

        study_pack = self._study_pack_service.generate_study_pack(
            StudyPackRequest(subject=request.subject, notes=request.notes)
        )

        if skill == "explain_notes":
            result = {"explanation": study_pack.explanation}
        elif skill == "summarize_notes":
            result = {"summary": study_pack.summary}
        elif skill == "generate_quiz":
            result = {"quiz_questions": study_pack.quiz_questions}
        else:
            result = {"flashcards": study_pack.flashcards}

        return {
            "request_id": request.request_id,
            "skill": skill,
            "result": result,
        }
