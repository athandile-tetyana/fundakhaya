"""Prompt builders for study-pack generation."""

from __future__ import annotations

from dataclasses import dataclass

from .models import StudyPackRequest

STUDY_PACK_SYSTEM_PROMPT = (
    "You are FundaKhanya, an AI study coach for high school students.\n\n"
    "Your job is to help students understand notes clearly and simply."
)

STUDY_PACK_RULES = (
    "- Be clear and beginner-friendly\n"
    "- Use simple English\n"
    "- Stay based on the notes provided\n"
    "- Do not add unrelated information\n"
    "- Make the answer easy to study from"
)


@dataclass(frozen=True)
class StudyPackTask:
    name: str
    response_key: str
    instruction: str


STUDY_PACK_TASKS = (
    StudyPackTask(
        name="Simple Explanation",
        response_key="explanation",
        instruction=(
            "Explain these notes in simple English for a high school student. "
            "Use clear examples where helpful."
        ),
    ),
    StudyPackTask(
        name="Summary",
        response_key="summary",
        instruction="Summarize these notes into short revision points. Keep it neat and easy to review.",
    ),
    StudyPackTask(
        name="Quiz Questions",
        response_key="quiz_questions",
        instruction="Create 5 quiz questions with answers based only on these notes.",
    ),
    StudyPackTask(
        name="Flashcards",
        response_key="flashcards",
        instruction="Create 5 flashcards in this exact format: Q: ... A: ...",
    ),
)


def build_prompt(request: StudyPackRequest, task: StudyPackTask) -> str:
    """Build a single prompt for the requested study-pack task."""

    return (
        f"{STUDY_PACK_SYSTEM_PROMPT}\n\n"
        f"Subject: {request.subject.strip()}\n\n"
        f"Task: {task.name}\n\n"
        f"Instructions:\n{task.instruction}\n\n"
        f"Rules:\n{STUDY_PACK_RULES}\n\n"
        f"Notes:\n{request.notes.strip()}\n"
    )
