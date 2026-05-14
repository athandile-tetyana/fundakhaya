from __future__ import annotations

from fundakhaya.models import DIFFICULTY_OPTIONS, LEARNING_MODE_OPTIONS, SUBJECT_OPTIONS

MIN_INPUT_CHARACTERS = 120

MODE_LABELS = {
    "study_pack": "Study Pack Mode",
    "explain_hard_question": "Explain a Hard Question",
    "solve_practice_question": "Solve Practice Question",
    "exam_revision": "Exam Revision Mode",
}

MODE_HELP_TEXT = {
    "study_pack": "Get a full study pack: simple explanation, summary, quiz questions, and flashcards.",
    "explain_hard_question": "Break a difficult question into simple language, key concepts, and clear guidance.",
    "solve_practice_question": "Solve textbook or exam-style questions with clear steps and reasoning.",
    "exam_revision": "Generate revision points, likely exam questions, common mistakes, and memory tips.",
}

MODE_INPUT_LABEL = {
    "study_pack": "Study Notes",
    "explain_hard_question": "Hard Question or Problem",
    "solve_practice_question": "Practice Question",
    "exam_revision": "Revision Material",
}

MODE_INPUT_PLACEHOLDER = {
    "study_pack": (
        "Example: Photosynthesis happens in chloroplasts... "
        "Include important terms, steps, and examples from class."
    ),
    "explain_hard_question": (
        "Example: Why does increasing temperature increase reaction rate in many reactions? "
        "I'm confused about particle collisions and activation energy."
    ),
    "solve_practice_question": (
        "Example: A car moves at 20 m/s for 15 seconds. How far does it travel? "
        "Show all working and units."
    ),
    "exam_revision": (
        "Example: Industrial Revolution - causes, effects on factories, urbanization, and labor conditions."
    ),
}

DEMO_SUBJECT = "Life Sciences"
DEMO_DIFFICULTY = "Intermediate"
DEMO_INPUT_BY_MODE = {
    "study_pack": (
        "Photosynthesis is the process plants use to make food. "
        "In chloroplasts, chlorophyll absorbs sunlight. Plants use that light energy to combine water "
        "from roots and carbon dioxide from the air to form glucose and oxygen. Glucose is used for "
        "growth and stored as starch, while oxygen is released into the atmosphere."
    ),
    "explain_hard_question": (
        "I do not understand this question: Explain how enzyme concentration affects reaction rate and why "
        "the effect changes when substrate becomes limited."
    ),
    "solve_practice_question": (
        "Solve: A ball is thrown upward at 15 m/s from ground level. Ignore air resistance. "
        "Find the maximum height using g = 9.8 m/s^2."
    ),
    "exam_revision": (
        "Topic: Cell division (mitosis and meiosis). Include stages, purpose, differences, and typical exam traps."
    ),
}


def get_mode_label(mode: str) -> str:
    return MODE_LABELS.get(mode, mode.replace("_", " ").title())


def get_mode_options() -> tuple[str, ...]:
    return LEARNING_MODE_OPTIONS


def get_subject_options() -> tuple[str, ...]:
    return SUBJECT_OPTIONS


def get_difficulty_options() -> tuple[str, ...]:
    return DIFFICULTY_OPTIONS


def get_demo_input(mode: str) -> str:
    return DEMO_INPUT_BY_MODE.get(mode, DEMO_INPUT_BY_MODE["study_pack"])


def validate_learning_input(
    mode: str,
    subject: str,
    difficulty: str,
    input_text: str,
    min_input_chars: int = MIN_INPUT_CHARACTERS,
) -> str | None:
    clean_mode = mode.strip()
    clean_subject = subject.strip()
    clean_difficulty = difficulty.strip()
    clean_input = input_text.strip()

    if not clean_mode:
        return "Please choose a learning mode before generating."
    if clean_mode not in LEARNING_MODE_OPTIONS:
        return "Please choose a valid learning mode."
    if not clean_subject:
        return "Please choose a subject before generating your learning support."
    if clean_subject not in SUBJECT_OPTIONS:
        return "Please choose a valid subject."
    if not clean_difficulty:
        return "Please choose a difficulty level before generating."
    if clean_difficulty not in DIFFICULTY_OPTIONS:
        return "Please choose a valid difficulty level."
    if not clean_input:
        return "Please enter notes or a question so FundaKhaya can help you learn."
    if len(clean_input) < min_input_chars:
        return (
            f"Your input is a bit short. Add at least {min_input_chars} characters "
            "for stronger learning support."
        )
    return None
