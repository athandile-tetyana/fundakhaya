import unittest

from fundakhaya.models import LearningRequest, StudyPackRequest
from fundakhaya.prompt_builder import (
    LEARNING_TASKS_BY_MODE,
    STUDY_PACK_TASKS,
    build_learning_prompt,
    build_prompt,
)


class PromptBuilderTests(unittest.TestCase):
    def test_prompt_includes_request_and_task_details(self) -> None:
        request = StudyPackRequest(subject="Life Sciences", notes="Photosynthesis uses light.")
        task = STUDY_PACK_TASKS[0]

        prompt = build_prompt(request, task)

        self.assertIn("FundaKhaya, an AI learning coach", prompt)
        self.assertIn("Subject: Life Sciences", prompt)
        self.assertIn("Task: Simple Explanation", prompt)
        self.assertIn(task.instruction, prompt)
        self.assertIn("Photosynthesis uses light.", prompt)

    def test_learning_prompt_includes_mode_difficulty_and_safety(self) -> None:
        request = LearningRequest(
            mode="explain_hard_question",
            subject="Mathematics",
            difficulty="Advanced",
            input_text="Is the Collatz Conjecture proven?",
        )
        task = LEARNING_TASKS_BY_MODE["explain_hard_question"][0]

        prompt = build_learning_prompt(request, task)

        self.assertIn("Learning Mode: Explain Hard Question", prompt)
        self.assertIn("Difficulty: Advanced", prompt)
        self.assertIn("Collatz Conjecture", prompt)
        self.assertIn("unsolved or a known open research problem", prompt)


if __name__ == "__main__":
    unittest.main()
