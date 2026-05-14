"""Agent Card metadata for A2A discovery."""

from __future__ import annotations

AGENT_NAME = "FundaKhaya"
AGENT_VERSION = "1.1.0"
AGENT_DESCRIPTION = (
    "AI learning coach for high school students. It supports study packs, hard question guidance, "
    "practice question solving, and exam revision support."
)

SKILLS = (
    {
        "id": "explain_notes",
        "name": "Explain Notes",
        "description": "Explain notes in simple, student-friendly English.",
        "tags": ["education", "explanation", "study"],
        "examples": ["Explain these Life Sciences notes to me."],
        "inputModes": ["application/json"],
        "outputModes": ["application/json"],
    },
    {
        "id": "summarize_notes",
        "name": "Summarize Notes",
        "description": "Summarize notes into short revision points.",
        "tags": ["education", "summary", "revision"],
        "examples": ["Summarize these Geography notes."],
        "inputModes": ["application/json"],
        "outputModes": ["application/json"],
    },
    {
        "id": "generate_quiz",
        "name": "Generate Quiz",
        "description": "Generate quiz questions and answers from notes.",
        "tags": ["education", "quiz", "assessment"],
        "examples": ["Generate a quiz from these math notes."],
        "inputModes": ["application/json"],
        "outputModes": ["application/json"],
    },
    {
        "id": "generate_flashcards",
        "name": "Generate Flashcards",
        "description": "Generate flashcards from notes for revision.",
        "tags": ["education", "flashcards", "revision"],
        "examples": ["Create flashcards from these history notes."],
        "inputModes": ["application/json"],
        "outputModes": ["application/json"],
    },
    {
        "id": "generate_learning_mode",
        "name": "Generate Learning Mode",
        "description": "Generate structured outputs for study pack, hard question, practice solving, or exam revision modes.",
        "tags": ["education", "revision", "exam", "problem-solving"],
        "examples": ["Help me solve this practice Mathematics question step by step."],
        "inputModes": ["application/json"],
        "outputModes": ["application/json"],
    },
)


def build_agent_card(base_url: str) -> dict:
    """Build the A2A Agent Card for FundaKhaya."""

    return {
        "protocolVersion": "1.0",
        "name": AGENT_NAME,
        "description": AGENT_DESCRIPTION,
        "version": AGENT_VERSION,
        "url": f"{base_url.rstrip('/')}/a2a/execute",
        "capabilities": {
            "streaming": False,
            "pushNotifications": False,
        },
        "defaultInputModes": ["application/json"],
        "defaultOutputModes": ["application/json"],
        "skills": list(SKILLS),
    }
