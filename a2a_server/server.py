"""Thin HTTP server exposing FundaKhaya as an A2A-compatible agent."""

from __future__ import annotations

import json
import logging
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from fundakhaya.config import get_settings
from fundakhaya.gemma_client import GemmaClient
from fundakhaya.learning_service import LearningService
from fundakhaya.study_pack_service import StudyPackService

from .agent_card import build_agent_card
from .executor import A2AExecutor, A2AGenerationError
from .models import A2AExecuteRequest, A2AValidationError

LOGGER = logging.getLogger("a2a_server")
LOGGER.addHandler(logging.NullHandler())
LOGGER.propagate = False


def _create_executor() -> A2AExecutor:
    settings = get_settings()
    client = GemmaClient(api_key=settings.google_api_key, model_name=settings.model_name)
    study_pack_service = StudyPackService(client)
    learning_service = LearningService(client, study_pack_service=study_pack_service)
    return A2AExecutor(
        study_pack_service=study_pack_service,
        learning_service=learning_service,
    )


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


def _configure_logging() -> None:
    LOGGER.handlers.clear()
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(levelname)s %(message)s"))
    LOGGER.addHandler(handler)
    LOGGER.setLevel(logging.INFO)


def _log_event(level: int, event: str, **fields: object) -> None:
    payload = {"event": event}
    payload.update(fields)
    LOGGER.log(level, json.dumps(payload, sort_keys=True))


class A2ARequestHandler(BaseHTTPRequestHandler):
    executor: A2AExecutor | None = None

    def do_GET(self) -> None:  # noqa: N802
        parsed_path = urlparse(self.path)
        _log_event(
            logging.INFO,
            "request_received",
            method="GET",
            path=parsed_path.path,
            client_ip=self.client_address[0],
        )

        if parsed_path.path == "/.well-known/agent-card.json":
            card = build_agent_card(_build_base_url(self))
            self._send_json(200, card)
            return

        if parsed_path.path == "/health":
            self._send_json(200, {"status": "ok"})
            return

        self._send_error(404, "not_found", "Not found.")

    def do_POST(self) -> None:  # noqa: N802
        parsed_path = urlparse(self.path)
        _log_event(
            logging.INFO,
            "request_received",
            method="POST",
            path=parsed_path.path,
            client_ip=self.client_address[0],
        )

        if parsed_path.path != "/a2a/execute":
            self._send_error(404, "not_found", "Not found.")
            return

        if self.executor is None:
            _log_event(logging.ERROR, "server_error", code="executor_not_configured")
            self._send_error(
                500, "server_not_ready", "Server executor is not configured."
            )
            return

        request_id: str | None = None

        try:
            payload = self._read_json_body()
            request = A2AExecuteRequest.from_payload(payload)
            request_id = request.request_id
            response = self.executor.execute(request)
        except json.JSONDecodeError:
            _log_event(logging.WARNING, "validation_failure", code="invalid_json")
            self._send_error(400, "invalid_json", "Request body must be valid JSON.")
            return
        except A2AValidationError as exc:
            _log_event(
                logging.WARNING,
                "validation_failure",
                code=exc.code,
                message=exc.message,
                request_id=request_id,
            )
            self._send_error(400, exc.code, exc.message, request_id=request_id)
            return
        except A2AGenerationError as exc:
            LOGGER.exception(
                json.dumps(
                    {
                        "event": "generation_failure",
                        "request_id": request_id,
                        "error": str(exc),
                    },
                    sort_keys=True,
                )
            )
            self._send_error(
                500,
                "generation_failed",
                "Failed to generate study content.",
                request_id=request_id,
            )
            return
        except Exception:  # pragma: no cover
            LOGGER.exception(
                json.dumps(
                    {"event": "internal_server_error", "request_id": request_id},
                    sort_keys=True,
                )
            )
            self._send_error(
                500, "internal_error", "Unexpected server error.", request_id=request_id
            )
            return

        _log_event(
            logging.INFO,
            "execution_success",
            request_id=response.get("request_id"),
            skill=response.get("skill"),
        )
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
            raise A2AValidationError(
                "invalid_payload_shape", "JSON request body must be an object."
            )
        return parsed

    def _send_error(
        self,
        status_code: int,
        code: str,
        message: str,
        request_id: str | None = None,
    ) -> None:
        payload = {"status": "error", "error": {"code": code, "message": message}}
        if request_id:
            payload["request_id"] = request_id
        self._send_json(status_code, payload)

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

    _configure_logging()
    A2ARequestHandler.executor = _create_executor()
    server = ThreadingHTTPServer((host, port), A2ARequestHandler)

    _log_event(logging.INFO, "server_startup", host=host, port=port)
    _log_event(
        logging.INFO,
        "server_routes",
        health="/health",
        agent_card="/.well-known/agent-card.json",
        execute="/a2a/execute",
    )

    server.serve_forever()


if __name__ == "__main__":
    run_server()
