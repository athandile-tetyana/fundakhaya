"""Application settings and environment loading."""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

DEFAULT_MODEL_NAME = "gemma-4-31b-it"
DEFAULT_APP_TITLE = "FundaKhanya"
DEFAULT_APP_SUBTITLE = "Your AI study coach for students."
DEFAULT_PAGE_ICON = "F"
DEFAULT_BUTTON_LABEL = "Generate Full Study Pack"
DEFAULT_SPINNER_MESSAGE = "Generating your study pack..."


@dataclass(frozen=True)
class AppSettings:
    google_api_key: str
    model_name: str = DEFAULT_MODEL_NAME
    app_title: str = DEFAULT_APP_TITLE
    app_subtitle: str = DEFAULT_APP_SUBTITLE
    page_icon: str = DEFAULT_PAGE_ICON
    button_label: str = DEFAULT_BUTTON_LABEL
    spinner_message: str = DEFAULT_SPINNER_MESSAGE


def get_settings(*, load_env: bool = True) -> AppSettings:
    """Load application settings from environment variables."""

    if load_env:
        load_dotenv()

    google_api_key = os.getenv("GOOGLE_API_KEY", "").strip()
    if not google_api_key:
        raise ValueError(
            "GOOGLE_API_KEY is not set. Add it to your environment or .env file."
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
    )
