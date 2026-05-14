"""Request and response models for study-pack generation."""

from __future__ import annotations

from dataclasses import dataclass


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

