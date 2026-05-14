import unittest

from a2a_server.executor import A2AExecutor
from a2a_server.models import A2AExecuteRequest, A2AValidationError
from fundakhaya.models import StudyPackResponse


class FakeStudyPackService:
    def __init__(self) -> None:
        self.calls = []

    def generate_study_pack(self, request):
        self.calls.append(request)
        return StudyPackResponse(
            explanation="Simple explanation",
            summary="Short summary",
            quiz_questions="Q1: ... A1: ...",
            flashcards="Q: ... A: ...",
        )


class A2AExecutorTests(unittest.TestCase):
    def test_explain_notes_skill_maps_to_explanation(self) -> None:
        service = FakeStudyPackService()
        executor = A2AExecutor(study_pack_service=service)

        response = executor.execute(
            A2AExecuteRequest(
                skill="explain_notes",
                subject="Physics",
                notes="Force equals mass times acceleration.",
                request_id="req-1",
            )
        )

        self.assertEqual(response["request_id"], "req-1")
        self.assertEqual(response["status"], "success")
        self.assertEqual(response["skill"], "explain_notes")
        self.assertEqual(response["result"], {"explanation": "Simple explanation"})
        self.assertEqual(len(service.calls), 1)

    def test_generate_quiz_skill_maps_to_quiz_questions(self) -> None:
        executor = A2AExecutor(study_pack_service=FakeStudyPackService())

        response = executor.execute(
            A2AExecuteRequest(
                skill="generate_quiz",
                subject="Biology",
                notes="Cells are basic units of life.",
            )
        )

        self.assertEqual(response["status"], "success")
        self.assertEqual(response["skill"], "generate_quiz")
        self.assertEqual(response["result"], {"quiz_questions": "Q1: ... A1: ..."})
        self.assertNotIn("request_id", response)

    def test_unsupported_skill_raises_error(self) -> None:
        executor = A2AExecutor(study_pack_service=FakeStudyPackService())

        with self.assertRaises(A2AValidationError) as context:
            executor.execute(
                A2AExecuteRequest(
                    skill="unknown_skill",
                    subject="Math",
                    notes="Algebra basics and equations.",
                )
            )

        self.assertEqual(context.exception.code, "unsupported_skill")

