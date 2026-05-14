import unittest

from fundakhaya.ui_helpers import MIN_INPUT_CHARACTERS, validate_learning_input


class UiHelpersTests(unittest.TestCase):
    def test_validate_learning_input_requires_mode(self) -> None:
        error = validate_learning_input(" ", "History", "Beginner", "Long enough text" * 20)
        self.assertEqual(error, "Please choose a learning mode before generating.")

    def test_validate_learning_input_requires_subject(self) -> None:
        error = validate_learning_input("study_pack", " ", "Beginner", "Long enough text" * 20)
        self.assertEqual(
            error,
            "Please choose a subject before generating your learning support.",
        )

    def test_validate_learning_input_requires_difficulty(self) -> None:
        error = validate_learning_input("study_pack", "History", " ", "Long enough text" * 20)
        self.assertEqual(error, "Please choose a difficulty level before generating.")

    def test_validate_learning_input_checks_minimum_length(self) -> None:
        error = validate_learning_input("study_pack", "History", "Beginner", "Short")
        self.assertEqual(
            error,
            f"Your input is a bit short. Add at least {MIN_INPUT_CHARACTERS} characters for stronger learning support.",
        )

    def test_validate_learning_input_accepts_valid_input(self) -> None:
        text = "Photosynthesis converts light energy into chemical energy in plants. " * 3
        error = validate_learning_input("study_pack", "Life Sciences", "Intermediate", text)
        self.assertIsNone(error)


if __name__ == "__main__":
    unittest.main()
