import unittest

from fundakhanya.ui_helpers import MIN_NOTES_CHARACTERS, validate_student_input


class UiHelpersTests(unittest.TestCase):
    def test_validate_student_input_requires_subject(self) -> None:
        error = validate_student_input("   ", "Valid notes with enough characters." * 4)
        self.assertEqual(
            error,
            "Please enter a subject before generating your study pack.",
        )

    def test_validate_student_input_requires_notes(self) -> None:
        error = validate_student_input("History", "   ")
        self.assertEqual(
            error,
            "Please paste your notes so FundaKhanya can help you study.",
        )

    def test_validate_student_input_checks_minimum_length(self) -> None:
        notes = "Short notes."
        error = validate_student_input("History", notes)
        self.assertEqual(
            error,
            f"Your notes are a bit short. Add at least {MIN_NOTES_CHARACTERS} characters so your study pack has better quality.",
        )

    def test_validate_student_input_accepts_valid_input(self) -> None:
        notes = "Photosynthesis converts light energy into chemical energy in plants. " * 3
        error = validate_student_input("Life Sciences", notes)
        self.assertIsNone(error)


if __name__ == "__main__":
    unittest.main()
