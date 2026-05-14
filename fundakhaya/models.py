"""Request and response models for FundaKhaya learning features."""

from __future__ import annotations

from dataclasses import dataclass

SUBJECT_OPTIONS = (
    "Mathematics",
    "Life Sciences",
    "Physical Sciences",
    "History",
    "Geography",
    "English",
    "Business Studies",
    "Computer Science",
    "Other",
)

DIFFICULTY_OPTIONS = (
    "Beginner",
    "Intermediate",
    "Advanced",
)

LEARNING_MODE_OPTIONS = (
    "study_pack",
    "explain_hard_question",
    "solve_practice_question",
    "exam_revision",
)


@dataclass(frozen=True)
class StudyPackRequest:
    subject: str
    notes: str


@dataclass(frozen=True)
class StudyPackResponse:
    explanation: str
    summary: str
    quiz_questions: str
    flashcards: str


@dataclass(frozen=True)
class LearningRequest:
    mode: str
    subject: str
    difficulty: str
    input_text: str


@dataclass(frozen=True)
class LearningSection:
    title: str
    content: str


@dataclass(frozen=True)
class LearningResponse:
    mode: str
    subject: str
    difficulty: str
    headline: str
    sections: tuple[LearningSection, ...]
