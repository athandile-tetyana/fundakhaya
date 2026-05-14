"""Backend orchestration for selecting direct or A2A generation flow."""

from __future__ import annotations

from .a2a_client import A2AClient
from .config import AppSettings
from .models import LearningRequest, LearningResponse, StudyPackRequest, StudyPackResponse


class UnsupportedBackendModeError(ValueError):
    """Raised when the selected backend mode is not supported."""


def generate_study_pack(
    request: StudyPackRequest,
    settings: AppSettings,
    direct_service=None,
    a2a_client: A2AClient | None = None,
) -> StudyPackResponse:
    if settings.backend_mode == "direct":
        if direct_service is None:
            raise UnsupportedBackendModeError(
                "Direct backend mode requires a configured StudyPackService."
            )
        return direct_service.generate_study_pack(request)
    if settings.backend_mode == "a2a":
        if a2a_client is None:
            raise UnsupportedBackendModeError(
                "A2A backend mode requires a configured A2A client."
            )
        return a2a_client.generate_study_pack(request.subject, request.notes)

    raise UnsupportedBackendModeError(
        f"Unsupported backend mode: {settings.backend_mode}."
    )


def generate_learning_response(
    request: LearningRequest,
    settings: AppSettings,
    direct_learning_service=None,
    a2a_client: A2AClient | None = None,
) -> LearningResponse:
    if settings.backend_mode == "direct":
        if direct_learning_service is None:
            raise UnsupportedBackendModeError(
                "Direct backend mode requires a configured LearningService."
            )
        return direct_learning_service.generate_learning_response(request)
    if settings.backend_mode == "a2a":
        if a2a_client is None:
            raise UnsupportedBackendModeError(
                "A2A backend mode requires a configured A2A client."
            )
        return a2a_client.generate_learning_response(request)

    raise UnsupportedBackendModeError(
        f"Unsupported backend mode: {settings.backend_mode}."
    )
