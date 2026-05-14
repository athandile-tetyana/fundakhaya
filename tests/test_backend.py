import unittest

from fundakhaya.backend import (
    UnsupportedBackendModeError,
    generate_learning_response,
    generate_study_pack,
)
from fundakhaya.config import AppSettings
from fundakhaya.models import LearningRequest, LearningResponse, LearningSection, StudyPackRequest, StudyPackResponse


class _DirectServiceStub:
    def __init__(self, response: StudyPackResponse) -> None:
        self.response = response
        self.called_with = None

    def generate_study_pack(self, request: StudyPackRequest) -> StudyPackResponse:
        self.called_with = request
        return self.response


class _DirectLearningServiceStub:
    def __init__(self, response: LearningResponse) -> None:
        self.response = response
        self.called_with = None

    def generate_learning_response(self, request: LearningRequest) -> LearningResponse:
        self.called_with = request
        return self.response


class _A2AClientStub:
    def __init__(self, study_pack_response: StudyPackResponse, learning_response: LearningResponse) -> None:
        self.study_pack_response = study_pack_response
        self.learning_response = learning_response
        self.called_study_pack = None
        self.called_learning = None

    def generate_study_pack(self, subject: str, notes: str) -> StudyPackResponse:
        self.called_study_pack = (subject, notes)
        return self.study_pack_response

    def generate_learning_response(self, request: LearningRequest) -> LearningResponse:
        self.called_learning = request
        return self.learning_response


class BackendTests(unittest.TestCase):
    def _learning_response(self) -> LearningResponse:
        return LearningResponse(
            mode="study_pack",
            subject="Life Sciences",
            difficulty="Intermediate",
            headline="Your Study Pack",
            sections=(LearningSection(title="A", content="B"),),
        )

    def test_generate_study_pack_uses_direct_mode_service(self) -> None:
        request = StudyPackRequest(subject="Math", notes="Algebra helps solve equations.")
        expected = StudyPackResponse("E", "S", "Q", "F")
        direct_service = _DirectServiceStub(expected)
        a2a_client = _A2AClientStub(StudyPackResponse("x", "x", "x", "x"), self._learning_response())

        settings = AppSettings(
            google_api_key="api-key",
            backend_mode="direct",
        )

        response = generate_study_pack(request, settings, direct_service, a2a_client)

        self.assertEqual(response, expected)
        self.assertEqual(direct_service.called_with, request)
        self.assertIsNone(a2a_client.called_study_pack)

    def test_generate_study_pack_uses_a2a_mode_client(self) -> None:
        request = StudyPackRequest(subject="Biology", notes="Cells have organelles.")
        expected = StudyPackResponse("E2", "S2", "Q2", "F2")
        direct_service = _DirectServiceStub(StudyPackResponse("x", "x", "x", "x"))
        a2a_client = _A2AClientStub(expected, self._learning_response())

        settings = AppSettings(
            google_api_key="",
            backend_mode="a2a",
            a2a_url="http://localhost:8010/a2a/execute",
        )

        response = generate_study_pack(request, settings, direct_service, a2a_client)

        self.assertEqual(response, expected)
        self.assertEqual(a2a_client.called_study_pack, ("Biology", "Cells have organelles."))
        self.assertIsNone(direct_service.called_with)

    def test_generate_learning_response_uses_direct_mode_service(self) -> None:
        request = LearningRequest(
            mode="exam_revision",
            subject="History",
            difficulty="Intermediate",
            input_text="Industrial Revolution causes and effects.",
        )
        expected = self._learning_response()
        direct_learning_service = _DirectLearningServiceStub(expected)
        a2a_client = _A2AClientStub(StudyPackResponse("x", "x", "x", "x"), expected)

        settings = AppSettings(google_api_key="api-key", backend_mode="direct")

        response = generate_learning_response(
            request,
            settings,
            direct_learning_service=direct_learning_service,
            a2a_client=a2a_client,
        )

        self.assertEqual(response, expected)
        self.assertEqual(direct_learning_service.called_with, request)
        self.assertIsNone(a2a_client.called_learning)

    def test_generate_learning_response_uses_a2a_mode_client(self) -> None:
        request = LearningRequest(
            mode="solve_practice_question",
            subject="Mathematics",
            difficulty="Beginner",
            input_text="Solve 2x + 4 = 12",
        )
        expected = self._learning_response()
        a2a_client = _A2AClientStub(StudyPackResponse("x", "x", "x", "x"), expected)

        settings = AppSettings(
            google_api_key="",
            backend_mode="a2a",
            a2a_url="http://localhost:8010/a2a/execute",
        )

        response = generate_learning_response(
            request,
            settings,
            direct_learning_service=None,
            a2a_client=a2a_client,
        )

        self.assertEqual(response, expected)
        self.assertEqual(a2a_client.called_learning, request)

    def test_generate_study_pack_rejects_invalid_backend_mode(self) -> None:
        request = StudyPackRequest(subject="History", notes="World War II ended in 1945.")
        settings = AppSettings(
            google_api_key="api-key",
            backend_mode="invalid",
        )

        with self.assertRaises(UnsupportedBackendModeError):
            generate_study_pack(request, settings, _DirectServiceStub(None), _A2AClientStub(None, None))


if __name__ == "__main__":
    unittest.main()
