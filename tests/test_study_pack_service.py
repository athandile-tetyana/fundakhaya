import unittest

from fundakhanya.models import StudyPackRequest
from fundakhanya.study_pack_service import StudyPackService


class FakeClient:
    def __init__(self) -> None:
        self.prompts = []

    def generate_text(self, prompt: str) -> str:
        self.prompts.append(prompt)
        if "Simple Explanation" in prompt:
            return "Explanation"
        if "Summary" in prompt:
            return "Summary"
        if "Quiz Questions" in prompt:
            return "Quiz"
        if "Flashcards" in prompt:
            return "Flashcards"
        return "Unknown"


class StudyPackServiceTests(unittest.TestCase):
    def test_generate_study_pack_calls_all_tasks(self) -> None:
        client = FakeClient()
        service = StudyPackService(client)

        response = service.generate_study_pack(
            StudyPackRequest(subject="Math", notes="Algebra basics.")
        )

        self.assertEqual(response.explanation, "Explanation")
        self.assertEqual(response.summary, "Summary")
        self.assertEqual(response.quiz_questions, "Quiz")
        self.assertEqual(response.flashcards, "Flashcards")
        self.assertEqual(len(client.prompts), 4)

    def test_generate_study_pack_validates_input(self) -> None:
        service = StudyPackService(FakeClient())

        with self.assertRaises(ValueError):
            service.generate_study_pack(StudyPackRequest(subject=" ", notes="Notes"))

        with self.assertRaises(ValueError):
            service.generate_study_pack(StudyPackRequest(subject="Math", notes=" "))
