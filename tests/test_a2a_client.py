import io
import json
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError

from fundakhaya.a2a_client import A2AClient, A2AResponseError, A2AServerUnavailableError
from fundakhaya.models import LearningRequest


class _FakeResponse:
    def __init__(self, payload: dict) -> None:
        self._raw = json.dumps(payload).encode("utf-8")

    def read(self) -> bytes:
        return self._raw

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        return None


class A2AClientTests(unittest.TestCase):
    def test_execute_skill_parses_success_response(self) -> None:
        client = A2AClient("http://localhost:8010/a2a/execute")
        payload = {
            "status": "success",
            "skill": "explain_notes",
            "result": {"explanation": "Cells are building blocks of life."},
        }

        with patch("fundakhaya.a2a_client.urlopen", return_value=_FakeResponse(payload)):
            result = client.execute_skill(
                "explain_notes",
                "Life Sciences",
                "Cells are the smallest units of life.",
            )

        self.assertEqual(result, {"explanation": "Cells are building blocks of life."})

    def test_execute_skill_parses_error_response(self) -> None:
        client = A2AClient("http://localhost:8010/a2a/execute")
        error_payload = {
            "status": "error",
            "error": {"code": "missing_subject", "message": "Subject is required."},
        }
        http_error = HTTPError(
            url="http://localhost:8010/a2a/execute",
            code=400,
            msg="Bad Request",
            hdrs=None,
            fp=io.BytesIO(json.dumps(error_payload).encode("utf-8")),
        )

        with patch("fundakhaya.a2a_client.urlopen", side_effect=http_error):
            with self.assertRaises(A2AResponseError) as context:
                client.execute_skill("explain_notes", "", "Valid notes body")

        self.assertIn("Subject is required.", str(context.exception))

    def test_execute_skill_handles_server_unavailable(self) -> None:
        client = A2AClient("http://localhost:8010/a2a/execute")

        with patch("fundakhaya.a2a_client.urlopen", side_effect=URLError("connection refused")):
            with self.assertRaises(A2AServerUnavailableError):
                client.execute_skill(
                    "summarize_notes",
                    "History",
                    "The Industrial Revolution changed economies and production.",
                )

    def test_generate_learning_response_parses_sections(self) -> None:
        client = A2AClient("http://localhost:8010/a2a/execute")
        payload = {
            "status": "success",
            "skill": "generate_learning_mode",
            "result": {
                "mode": "exam_revision",
                "subject": "History",
                "difficulty": "Intermediate",
                "headline": "Exam Revision Kit",
                "sections": [
                    {"title": "Key Points", "content": "Point 1"},
                    {"title": "Common Mistakes", "content": "Mistake 1"},
                ],
            },
        }

        with patch("fundakhaya.a2a_client.urlopen", return_value=_FakeResponse(payload)):
            response = client.generate_learning_response(
                LearningRequest(
                    mode="exam_revision",
                    subject="History",
                    difficulty="Intermediate",
                    input_text="Industrial Revolution causes and effects.",
                )
            )

        self.assertEqual(response.mode, "exam_revision")
        self.assertEqual(len(response.sections), 2)


if __name__ == "__main__":
    unittest.main()
