import json
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from a2a_server.executor import A2AExecutor
from a2a_server.server import A2ARequestHandler, ThreadingHTTPServer
from fundakhaya.models import LearningResponse, LearningSection, StudyPackResponse


class FakeStudyPackService:
    def generate_study_pack(self, request):
        return StudyPackResponse(
            explanation=f"Explain: {request.subject}",
            summary=f"Summary: {request.subject}",
            quiz_questions=f"Quiz: {request.subject}",
            flashcards=f"Flashcards: {request.subject}",
        )


class FakeLearningService:
    def generate_learning_response(self, request):
        return LearningResponse(
            mode=request.mode,
            subject=request.subject,
            difficulty=request.difficulty,
            headline="Learning Mode Output",
            sections=(
                LearningSection(title="Section 1", content=f"Mode: {request.mode}"),
                LearningSection(title="Section 2", content=f"Difficulty: {request.difficulty}"),
            ),
        )


class A2AServerEndpointTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        A2ARequestHandler.executor = A2AExecutor(
            study_pack_service=FakeStudyPackService(),
            learning_service=FakeLearningService(),
        )
        cls._server = ThreadingHTTPServer(("127.0.0.1", 0), A2ARequestHandler)
        cls._port = cls._server.server_address[1]
        cls._thread = threading.Thread(target=cls._server.serve_forever, daemon=True)
        cls._thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls._server.shutdown()
        cls._server.server_close()
        cls._thread.join(timeout=2)
        A2ARequestHandler.executor = None

    def _url(self, path: str) -> str:
        return f"http://127.0.0.1:{self._port}{path}"

    def _get_json(self, path: str):
        with urlopen(self._url(path), timeout=5) as response:
            body = json.loads(response.read().decode("utf-8"))
            return response.status, body

    def _post_json(self, payload, raw_body: str | None = None):
        if raw_body is None:
            body = json.dumps(payload)
        else:
            body = raw_body

        request = Request(
            self._url("/a2a/execute"),
            data=body.encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urlopen(request, timeout=5) as response:
                return response.status, json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            return exc.code, json.loads(exc.read().decode("utf-8"))

    def test_get_health(self) -> None:
        status, body = self._get_json("/health")
        self.assertEqual(status, 200)
        self.assertEqual(body, {"status": "ok"})

    def test_get_agent_card(self) -> None:
        status, card = self._get_json("/.well-known/agent-card.json")
        self.assertEqual(status, 200)
        self.assertEqual(card["name"], "FundaKhaya")
        self.assertEqual(card["url"], self._url("/a2a/execute"))

    def test_execute_explain_notes(self) -> None:
        status, body = self._post_json(
            {
                "skill": "explain_notes",
                "request_id": "req-101",
                "input": {
                    "subject": "Geography",
                    "notes": "South Africa has diverse climates across provinces.",
                },
            }
        )
        self.assertEqual(status, 200)
        self.assertEqual(body["status"], "success")
        self.assertEqual(body["request_id"], "req-101")
        self.assertEqual(body["skill"], "explain_notes")
        self.assertEqual(body["result"], {"explanation": "Explain: Geography"})

    def test_execute_summarize_notes(self) -> None:
        status, body = self._post_json(
            {
                "skill": "summarize_notes",
                "subject": "History",
                "notes": "The Industrial Revolution transformed production and transport.",
            }
        )
        self.assertEqual(status, 200)
        self.assertEqual(body["status"], "success")
        self.assertEqual(body["skill"], "summarize_notes")
        self.assertEqual(body["result"], {"summary": "Summary: History"})

    def test_execute_generate_quiz(self) -> None:
        status, body = self._post_json(
            {
                "skill": "generate_quiz",
                "subject": "Life Sciences",
                "notes": "Cells contain organelles that perform specific functions.",
            }
        )
        self.assertEqual(status, 200)
        self.assertEqual(body["status"], "success")
        self.assertEqual(body["skill"], "generate_quiz")
        self.assertEqual(body["result"], {"quiz_questions": "Quiz: Life Sciences"})

    def test_execute_generate_flashcards(self) -> None:
        status, body = self._post_json(
            {
                "skill": "generate_flashcards",
                "subject": "Mathematics",
                "notes": "Linear equations can be graphed as straight lines on a plane.",
            }
        )
        self.assertEqual(status, 200)
        self.assertEqual(body["status"], "success")
        self.assertEqual(body["skill"], "generate_flashcards")
        self.assertEqual(body["result"], {"flashcards": "Flashcards: Mathematics"})

    def test_execute_generate_learning_mode(self) -> None:
        status, body = self._post_json(
            {
                "skill": "generate_learning_mode",
                "input": {
                    "mode": "solve_practice_question",
                    "subject": "Mathematics",
                    "difficulty": "Intermediate",
                    "notes": "Solve: 2x + 4 = 12 and explain each step.",
                },
            }
        )
        self.assertEqual(status, 200)
        self.assertEqual(body["status"], "success")
        self.assertEqual(body["skill"], "generate_learning_mode")
        self.assertEqual(body["result"]["mode"], "solve_practice_question")
        self.assertEqual(len(body["result"]["sections"]), 2)

    def test_execute_unsupported_skill(self) -> None:
        status, body = self._post_json(
            {
                "skill": "translate_notes",
                "subject": "English",
                "notes": "Poetry uses rhythm and imagery to convey meaning.",
            }
        )
        self.assertEqual(status, 400)
        self.assertEqual(body["status"], "error")
        self.assertEqual(body["error"]["code"], "unsupported_skill")

    def test_execute_missing_subject(self) -> None:
        status, body = self._post_json(
            {
                "skill": "summarize_notes",
                "subject": "   ",
                "notes": "This is long enough to pass the notes length validation.",
            }
        )
        self.assertEqual(status, 400)
        self.assertEqual(body["status"], "error")
        self.assertEqual(body["error"]["code"], "missing_subject")

    def test_execute_missing_notes(self) -> None:
        status, body = self._post_json(
            {
                "skill": "summarize_notes",
                "subject": "Physical Sciences",
                "notes": "   ",
            }
        )
        self.assertEqual(status, 400)
        self.assertEqual(body["status"], "error")
        self.assertEqual(body["error"]["code"], "missing_notes")

    def test_execute_invalid_payload(self) -> None:
        status, body = self._post_json(payload=None, raw_body="[]")
        self.assertEqual(status, 400)
        self.assertEqual(body["status"], "error")
        self.assertEqual(body["error"]["code"], "invalid_payload_shape")

    def test_execute_invalid_json(self) -> None:
        status, body = self._post_json(payload=None, raw_body="{bad-json")
        self.assertEqual(status, 400)
        self.assertEqual(body["status"], "error")
        self.assertEqual(body["error"]["code"], "invalid_json")
