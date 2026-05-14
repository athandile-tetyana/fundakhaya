"""Prompt builders for study-pack and learning-mode generation."""

from __future__ import annotations

from dataclasses import dataclass

from .models import LearningRequest, StudyPackRequest

STUDY_PACK_SYSTEM_PROMPT = (
    "You are FundaKhaya, an AI learning coach for high school students.\n\n"
    "Your job is to explain clearly, stay accurate, and help students build confidence."
)

STUDY_PACK_RULES = (
    "- Be clear and beginner-friendly\n"
    "- Use simple English\n"
    "- Stay based on the student's input\n"
    "- Do not add unrelated information\n"
    "- Make the answer easy to study from"
)

LEARNING_SAFETY_RULES = (
    "- If a question is unsolved or a known open research problem (for example, the Collatz Conjecture), "
    "say clearly that it is unsolved.\n"
    "- Do not claim a proof for unsolved research problems.\n"
    "- When uncertain, state uncertainty and guide the student to verify with a teacher or textbook."
)

MODE_HEADLINES = {
    "study_pack": "Your Study Pack",
    "explain_hard_question": "Hard Question Breakdown",
    "solve_practice_question": "Practice Question Walkthrough",
    "exam_revision": "Exam Revision Kit",
}


@dataclass(frozen=True)
class StudyPackTask:
    name: str
    response_key: str
    instruction: str


@dataclass(frozen=True)
class LearningTask:
    title: str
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


LEARNING_TASKS_BY_MODE = {
    "explain_hard_question": (
        LearningTask(
            title="Question in Simple Language",
            instruction="Rewrite the student's question in simpler language without changing meaning.",
        ),
        LearningTask(
            title="Key Concepts",
            instruction="List and explain the key concepts the student needs before solving it.",
        ),
        LearningTask(
            title="Break It Into Parts",
            instruction="Break the question into smaller parts in a logical order.",
        ),
        LearningTask(
            title="Step-by-Step Guidance",
            instruction="Guide the student through steps to approach the question without claiming impossible certainty.",
        ),
    ),
    "solve_practice_question": (
        LearningTask(
            title="Step-by-Step Solution",
            instruction="Provide a clear step-by-step solution for this textbook or exam-style question.",
        ),
        LearningTask(
            title="Why Each Step Matters",
            instruction="Explain why each major step is important so the student learns the method.",
        ),
        LearningTask(
            title="Verification Note",
            instruction="Add a short reminder on how to verify the final answer with a teacher or textbook.",
        ),
    ),
    "exam_revision": (
        LearningTask(
            title="Key Points",
            instruction="Create concise key revision points from the student's material.",
        ),
        LearningTask(
            title="Likely Exam Questions",
            instruction="Generate likely exam-style questions based on the input.",
        ),
        LearningTask(
            title="Common Mistakes",
            instruction="List common student mistakes related to this topic and how to avoid them.",
        ),
        LearningTask(
            title="Memory Tips",
            instruction="Give practical memory tips or mnemonics to remember the topic.",
        ),
    ),
}


def build_prompt(request: StudyPackRequest, task: StudyPackTask) -> str:
    """Build a single prompt for the requested study-pack task."""

    return (
        f"{STUDY_PACK_SYSTEM_PROMPT}\n\n"
        f"Subject: {request.subject.strip()}\n\n"
        "Learning Mode: Study Pack\n\n"
        f"Task: {task.name}\n\n"
        f"Instructions:\n{task.instruction}\n\n"
        f"Rules:\n{STUDY_PACK_RULES}\n\n"
        f"Safety:\n{LEARNING_SAFETY_RULES}\n\n"
        f"Student Input:\n{request.notes.strip()}\n"
    )


def build_learning_prompt(request: LearningRequest, task: LearningTask) -> str:
    """Build a prompt for non-study-pack learning modes."""

    mode_name = request.mode.strip().replace("_", " ").title()

    return (
        f"{STUDY_PACK_SYSTEM_PROMPT}\n\n"
        f"Subject: {request.subject.strip()}\n"
        f"Difficulty: {request.difficulty.strip()}\n"
        f"Learning Mode: {mode_name}\n\n"
        f"Task Section: {task.title}\n\n"
        f"Instructions:\n{task.instruction}\n\n"
        f"Rules:\n{STUDY_PACK_RULES}\n\n"
        f"Safety:\n{LEARNING_SAFETY_RULES}\n\n"
        f"Student Input:\n{request.input_text.strip()}\n"
    )
