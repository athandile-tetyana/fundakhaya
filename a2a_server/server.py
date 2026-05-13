"""Thin HTTP server exposing FundaKhanya as an A2A-compatible agent."""

from __future__ import annotations

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from fundakhanya.config import get_settings
from fundakhanya.gemma_client import GemmaClient
from fundakhanya.study_pack_service import StudyPackService

from .agent_card import build_agent_card
from .executor import A2AExecutionError, A2AExecutor
from .models import A2AExecuteRequest


def _create_executor() -> A2AExecutor:
    settings = get_settings()
    service = StudyPackService(
        GemmaClient(api_key=settings.google_api_key, model_name=settings.model_name)
    )
    return A2AExecutor(study_pack_service=service)


def _get_server_host() -> str:
    return os.getenv("A2A_SERVER_HOST", "127.0.0.1").strip() or "127.0.0.1"


def _get_server_port() -> int:
    raw_port = os.getenv("A2A_SERVER_PORT", "8010").strip() or "8010"
    return int(raw_port)


def _build_base_url(handler: BaseHTTPRequestHandler) -> str:
    host_header = handler.headers.get("Host")
    if host_header:
        return f"http://{host_header}"
    return f"http://{_get_server_host()}:{_get_server_port()}"


class A2ARequestHandler(BaseHTTPRequestHandler):
    executor: A2AExecutor | None = None

    def do_GET(self) -> None:  # noqa: N802
        parsed_path = urlparse(self.path)
        if parsed_path.path == "/.well-known/agent-card.json":
            card = build_agent_card(_build_base_url(self))
            self._send_json(200, card)
            return

        if parsed_path.path == "/health":
            self._send_json(200, {"status": "ok"})
            return

        self._send_json(404, {"error": "Not found"})

    def do_POST(self) -> None:  # noqa: N802
        parsed_path = urlparse(self.path)
        if parsed_path.path != "/a2a/execute":
            self._send_json(404, {"error": "Not found"})
            return

        if self.executor is None:
            self._send_json(500, {"error": "Server executor is not configured"})
            return

        try:
            payload = self._read_json_body()
            request = A2AExecuteRequest.from_payload(payload)
            response = self.executor.execute(request)
        except json.JSONDecodeError:
            self._send_json(400, {"error": "Request body must be valid JSON"})
            return
        except A2AExecutionError as exc:
            self._send_json(400, {"error": str(exc)})
            return
        except ValueError as exc:
            self._send_json(400, {"error": str(exc)})
            return
        except Exception as exc:  # pragma: no cover
            self._send_json(500, {"error": f"Unexpected server error: {exc}"})
            return

        self._send_json(200, response)

    def log_message(self, format: str, *args) -> None:  # noqa: A003
        return

    def _read_json_body(self) -> dict:
        content_length = int(self.headers.get("Content-Length", "0"))
        raw_body = self.rfile.read(content_length)
        if not raw_body:
            return {}
        parsed = json.loads(raw_body.decode("utf-8"))
        if not isinstance(parsed, dict):
            raise ValueError("JSON request body must be an object.")
        return parsed

    def _send_json(self, status_code: int, payload: dict) -> None:
        encoded = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)


def run_server() -> None:
    host = _get_server_host()
    port = _get_server_port()

    A2ARequestHandler.executor = _create_executor()
    server = ThreadingHTTPServer((host, port), A2ARequestHandler)

    print(f"FundaKhanya A2A server running on http://{host}:{port}")
    print("Agent card: /.well-known/agent-card.json")
    print("Execute endpoint: /a2a/execute")

    server.serve_forever()


if __name__ == "__main__":
    run_server()
