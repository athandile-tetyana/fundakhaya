"""A2A server package for exposing FundaKhanya capabilities."""

from .agent_card import build_agent_card
from .executor import A2AExecutor, A2AExecutionError
from .models import A2AExecuteRequest

__all__ = [
    "A2AExecuteRequest",
    "A2AExecutionError",
    "A2AExecutor",
    "build_agent_card",
]
