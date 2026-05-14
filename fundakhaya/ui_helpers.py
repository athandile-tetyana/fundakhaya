from __future__ import annotations

MIN_NOTES_CHARACTERS = 120
DEMO_SUBJECT = "Life Sciences"
DEMO_NOTES = (
    "Photosynthesis is the process plants use to make food. "
    "In chloroplasts, chlorophyll absorbs sunlight. "
    "Plants use that light energy to combine water from roots and carbon dioxide from the air "
    "to form glucose and oxygen. Glucose is used for growth and stored as starch, while oxygen is "
    "released into the atmosphere. Factors like light intensity, carbon dioxide levels, and temperature "
    "affect the rate of photosynthesis."
)


def validate_student_input(subject: str, notes: str, min_notes_chars: int = MIN_NOTES_CHARACTERS) -> str | None:
    """Return an error message if user input is invalid; otherwise return None."""

    clean_subject = subject.strip()
    clean_notes = notes.strip()

    if not clean_subject:
        return "Please enter a subject before generating your study pack."
    if not clean_notes:
        return "Please paste your notes so FundaKhaya can help you study."
    if len(clean_notes) < min_notes_chars:
        return (
            f"Your notes are a bit short. Add at least {min_notes_chars} characters "
            "so your study pack has better quality."
        )
    return None

