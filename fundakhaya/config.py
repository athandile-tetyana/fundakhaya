"""Application settings and environment loading."""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

DEFAULT_MODEL_NAME = "gemma-4-31b-it"
DEFAULT_APP_TITLE = "FundaKhaya"
DEFAULT_APP_SUBTITLE = "Your AI study coach for students."
DEFAULT_PAGE_ICON = "F"
DEFAULT_BUTTON_LABEL = "Generate Full Study Pack"
DEFAULT_SPINNER_MESSAGE = "Generating your study pack..."
DEFAULT_BACKEND_MODE = "direct"
DEFAULT_A2A_URL = "http://localhost:8010/a2a/execute"
SUPPORTED_BACKEND_MODES = ("direct", "a2a")
ENV_BACKEND_MODE = "FUNDAKHAYA_BACKEND_MODE"
ENV_A2A_URL = "FUNDAKHAYA_A2A_URL"
LEGACY_ENV_BACKEND_MODE = "FUNDAKHANYA_BACKEND_MODE"
LEGACY_ENV_A2A_URL = "FUNDAKHANYA_A2A_URL"


@dataclass(frozen=True)
class AppSettings:
    google_api_key: str
    model_name: str = DEFAULT_MODEL_NAME
    app_title: str = DEFAULT_APP_TITLE
    app_subtitle: str = DEFAULT_APP_SUBTITLE
    page_icon: str = DEFAULT_PAGE_ICON
    button_label: str = DEFAULT_BUTTON_LABEL
    spinner_message: str = DEFAULT_SPINNER_MESSAGE
    backend_mode: str = DEFAULT_BACKEND_MODE
    a2a_url: str = DEFAULT_A2A_URL


def _read_backend_mode() -> str:
    backend_mode = os.getenv(
        ENV_BACKEND_MODE,
        os.getenv(LEGACY_ENV_BACKEND_MODE, DEFAULT_BACKEND_MODE),
    ).strip().lower()
    if backend_mode not in SUPPORTED_BACKEND_MODES:
        supported = ", ".join(SUPPORTED_BACKEND_MODES)
        raise ValueError(
            f"Invalid {ENV_BACKEND_MODE}: '{backend_mode}'. Supported modes: {supported}."
        )
    return backend_mode


def get_settings(*, load_env: bool = True) -> AppSettings:
    """Load application settings from environment variables."""

    if load_env:
        load_dotenv()

    backend_mode = _read_backend_mode()

    # Prefer GEMINI_API_KEY over GOOGLE_API_KEY for backward compatibility
    google_api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not google_api_key:
        google_api_key = os.getenv("GOOGLE_API_KEY", "").strip()
    
    if backend_mode == "direct" and not google_api_key:
        raise ValueError(
            "GEMINI_API_KEY (or GOOGLE_API_KEY) is required in direct mode. "
            "Add it to your environment or .env file."
        )

    return AppSettings(
        google_api_key=google_api_key,
        model_name=os.getenv("GEMMA_MODEL", DEFAULT_MODEL_NAME).strip() or DEFAULT_MODEL_NAME,
        app_title=os.getenv("APP_TITLE", DEFAULT_APP_TITLE).strip() or DEFAULT_APP_TITLE,
        app_subtitle=os.getenv("APP_SUBTITLE", DEFAULT_APP_SUBTITLE).strip()
        or DEFAULT_APP_SUBTITLE,
        page_icon=os.getenv("APP_PAGE_ICON", DEFAULT_PAGE_ICON).strip() or DEFAULT_PAGE_ICON,
        button_label=os.getenv("APP_BUTTON_LABEL", DEFAULT_BUTTON_LABEL).strip()
        or DEFAULT_BUTTON_LABEL,
        spinner_message=os.getenv("APP_SPINNER_MESSAGE", DEFAULT_SPINNER_MESSAGE).strip()
        or DEFAULT_SPINNER_MESSAGE,
        backend_mode=backend_mode,
        a2a_url=os.getenv(
            ENV_A2A_URL,
            os.getenv(LEGACY_ENV_A2A_URL, DEFAULT_A2A_URL),
        ).strip()
        or DEFAULT_A2A_URL,
    )

