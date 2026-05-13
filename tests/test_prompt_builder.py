import unittest

from fundakhanya.models import StudyPackRequest
from fundakhanya.prompt_builder import STUDY_PACK_TASKS, build_prompt


class PromptBuilderTests(unittest.TestCase):
    def test_prompt_includes_request_and_task_details(self) -> None:
        request = StudyPackRequest(subject="Life Sciences", notes="Photosynthesis uses light.")
        task = STUDY_PACK_TASKS[0]

        prompt = build_prompt(request, task)

        self.assertIn("FundaKhanya, an AI study coach", prompt)
        self.assertIn("Subject: Life Sciences", prompt)
        self.assertIn("Task: Simple Explanation", prompt)
        self.assertIn(task.instruction, prompt)
        self.assertIn("Photosynthesis uses light.", prompt)
