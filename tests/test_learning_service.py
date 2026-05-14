import unittest

from fundakhaya.learning_service import LearningService, LearningValidationError
from fundakhaya.models import LearningRequest, StudyPackResponse


class FakeClient:
    def __init__(self) -> None:
        self.prompts = []

    def generate_text(self, prompt: str) -> str:
        self.prompts.append(prompt)
        if "Task Section: Key Concepts" in prompt:
            return "Concept 1"
        if "Task Section: Question in Simple Language" in prompt:
            return "Simple question"
        if "Task Section: Break It Into Parts" in prompt:
            return "Part A, Part B"
        if "Task Section: Step-by-Step Guidance" in prompt:
            return "Step guidance"
        return "Generated section"


class FakeStudyPackService:
    def generate_study_pack(self, request):
        return StudyPackResponse(
            explanation="Study explanation",
            summary="Study summary",
            quiz_questions="Study quiz",
            flashcards="Study flashcards",
        )


class LearningServiceTests(unittest.TestCase):
    def test_study_pack_mode_reuses_study_pack_service(self) -> None:
        service = LearningService(FakeClient(), study_pack_service=FakeStudyPackService())

        response = service.generate_learning_response(
            LearningRequest(
                mode="study_pack",
                subject="Life Sciences",
                difficulty="Intermediate",
                input_text="Photosynthesis details that are clearly longer than minimum length.",
            )
        )

        self.assertEqual(response.mode, "study_pack")
        self.assertEqual(response.headline, "Your Study Pack")
        self.assertEqual(len(response.sections), 4)
        self.assertEqual(response.sections[0].title, "Simple Explanation")

    def test_explain_hard_question_mode_generates_sections(self) -> None:
        client = FakeClient()
        service = LearningService(client, study_pack_service=FakeStudyPackService())

        response = service.generate_learning_response(
            LearningRequest(
                mode="explain_hard_question",
                subject="Mathematics",
                difficulty="Advanced",
                input_text="Explain whether the Collatz Conjecture is proven and why it is hard.",
            )
        )

        self.assertEqual(response.mode, "explain_hard_question")
        self.assertEqual(len(response.sections), 4)
        self.assertGreaterEqual(len(client.prompts), 4)

    def test_learning_service_validates_subject(self) -> None:
        service = LearningService(FakeClient(), study_pack_service=FakeStudyPackService())

        with self.assertRaises(LearningValidationError):
            service.generate_learning_response(
                LearningRequest(
                    mode="study_pack",
                    subject="Chemistry",
                    difficulty="Beginner",
                    input_text="This input is long enough to pass length validation.",
                )
            )


if __name__ == "__main__":
    unittest.main()
