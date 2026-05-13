"""Agent Card metadata for A2A discovery."""

from __future__ import annotations

AGENT_NAME = "FundaKhanya"
AGENT_VERSION = "1.0.0"
AGENT_DESCRIPTION = (
    "AI study coach for high school students. It explains notes, summarizes content, "
    "creates quiz questions, and generates flashcards."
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
)


def build_agent_card(base_url: str) -> dict:
    """Build the A2A Agent Card for FundaKhanya."""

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
