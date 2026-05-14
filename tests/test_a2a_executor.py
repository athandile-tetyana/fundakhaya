import unittest

from a2a_server.executor import A2AExecutor
from a2a_server.models import A2AExecuteRequest, A2AValidationError
from fundakhaya.models import LearningResponse, LearningSection, StudyPackResponse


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


class FakeLearningService:
    def __init__(self) -> None:
        self.calls = []

    def generate_learning_response(self, request):
        self.calls.append(request)
        return LearningResponse(
            mode=request.mode,
            subject=request.subject,
            difficulty=request.difficulty,
            headline="Learning Headline",
            sections=(
                LearningSection(title="Section A", content="Content A"),
                LearningSection(title="Section B", content="Content B"),
            ),
        )


class A2AExecutorTests(unittest.TestCase):
    def test_explain_notes_skill_maps_to_explanation(self) -> None:
        service = FakeStudyPackService()
        executor = A2AExecutor(study_pack_service=service, learning_service=FakeLearningService())

        response = executor.execute(
            A2AExecuteRequest(
                skill="explain_notes",
                subject="Physical Sciences",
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
        executor = A2AExecutor(
            study_pack_service=FakeStudyPackService(),
            learning_service=FakeLearningService(),
        )

        response = executor.execute(
            A2AExecuteRequest(
                skill="generate_quiz",
                subject="Life Sciences",
                notes="Cells are basic units of life.",
            )
        )

        self.assertEqual(response["status"], "success")
        self.assertEqual(response["skill"], "generate_quiz")
        self.assertEqual(response["result"], {"quiz_questions": "Q1: ... A1: ..."})
        self.assertNotIn("request_id", response)

    def test_generate_learning_mode_returns_structured_sections(self) -> None:
        learning_service = FakeLearningService()
        executor = A2AExecutor(
            study_pack_service=FakeStudyPackService(),
            learning_service=learning_service,
        )

        response = executor.execute(
            A2AExecuteRequest(
                skill="generate_learning_mode",
                subject="Mathematics",
                notes="Solve: 2x + 4 = 12, show each step clearly.",
                mode="solve_practice_question",
                difficulty="Intermediate",
            )
        )

        self.assertEqual(response["status"], "success")
        self.assertEqual(response["skill"], "generate_learning_mode")
        self.assertEqual(response["result"]["headline"], "Learning Headline")
        self.assertEqual(len(response["result"]["sections"]), 2)
        self.assertEqual(len(learning_service.calls), 1)

    def test_unsupported_skill_raises_error(self) -> None:
        executor = A2AExecutor(
            study_pack_service=FakeStudyPackService(),
            learning_service=FakeLearningService(),
        )

        with self.assertRaises(A2AValidationError) as context:
            executor.execute(
                A2AExecuteRequest(
                    skill="unknown_skill",
                    subject="Mathematics",
                    notes="Algebra basics and equations.",
                )
            )

        self.assertEqual(context.exception.code, "unsupported_skill")


if __name__ == "__main__":
    unittest.main()
