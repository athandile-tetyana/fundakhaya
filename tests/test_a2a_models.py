import unittest

from a2a_server.models import A2AExecuteRequest, A2AValidationError
from fundakhaya.models import DIFFICULTY_OPTIONS, LEARNING_MODE_OPTIONS, SUBJECT_OPTIONS


class A2AExecuteRequestModelTests(unittest.TestCase):
    def test_from_payload_accepts_input_object(self) -> None:
        request = A2AExecuteRequest.from_payload(
            {
                "skill": " summarize_notes ",
                "request_id": " req-1 ",
                "input": {"subject": " Geography ", "notes": " Long valid notes text. "},
            }
        )

        self.assertEqual(request.skill, "summarize_notes")
        self.assertEqual(request.subject, "Geography")
        self.assertEqual(request.notes, "Long valid notes text.")
        self.assertEqual(request.request_id, "req-1")

    def test_from_payload_rejects_invalid_input_shape(self) -> None:
        with self.assertRaises(A2AValidationError) as context:
            A2AExecuteRequest.from_payload(
                {"skill": "summarize_notes", "input": "not-an-object"}
            )

        self.assertEqual(context.exception.code, "invalid_payload_shape")

    def test_validate_rejects_missing_skill(self) -> None:
        request = A2AExecuteRequest(skill=" ", subject="Mathematics", notes="Enough content here.")

        with self.assertRaises(A2AValidationError) as context:
            request.validate()

        self.assertEqual(context.exception.code, "missing_skill")

    def test_validate_rejects_short_notes(self) -> None:
        request = A2AExecuteRequest(skill="explain_notes", subject="Mathematics", notes="Too short")

        with self.assertRaises(A2AValidationError) as context:
            request.validate()

        self.assertEqual(context.exception.code, "notes_too_short")

    def test_validate_rejects_invalid_subject_when_list_provided(self) -> None:
        request = A2AExecuteRequest(skill="explain_notes", subject="Chemistry", notes="This text is long enough")

        with self.assertRaises(A2AValidationError) as context:
            request.validate(supported_subjects=SUBJECT_OPTIONS)

        self.assertEqual(context.exception.code, "invalid_subject")

    def test_validate_requires_mode_and_difficulty_for_learning_skill(self) -> None:
        request = A2AExecuteRequest(
            skill="generate_learning_mode",
            subject="History",
            notes="This text is long enough for validation.",
        )

        with self.assertRaises(A2AValidationError) as context:
            request.validate(
                supported_subjects=SUBJECT_OPTIONS,
                supported_modes=LEARNING_MODE_OPTIONS,
                supported_difficulties=DIFFICULTY_OPTIONS,
            )

        self.assertEqual(context.exception.code, "missing_mode")


if __name__ == "__main__":
    unittest.main()
