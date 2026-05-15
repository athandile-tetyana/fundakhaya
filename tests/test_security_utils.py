import unittest

from fundakhaya.security_utils import sanitize_api_key, sanitize_error_message


class SecurityUtilsTests(unittest.TestCase):
    def test_sanitize_api_key_with_specific_key(self) -> None:
        text = "Error: Invalid API key AIzaSyABC123XYZ789"
        api_key = "AIzaSyABC123XYZ789"
        result = sanitize_api_key(text, api_key)
        self.assertEqual(result, "Error: Invalid API key [REDACTED_API_KEY]")

    def test_sanitize_api_key_with_google_pattern(self) -> None:
        text = "Authentication failed with key AIzaSyABC123XYZ789DEF456GHI"
        result = sanitize_api_key(text)
        self.assertEqual(result, "Authentication failed with key [REDACTED_API_KEY]")

    def test_sanitize_api_key_with_openai_pattern(self) -> None:
        text = "Error with key sk-1234567890abcdefghij"
        result = sanitize_api_key(text)
        self.assertEqual(result, "Error with key [REDACTED_API_KEY]")

    def test_sanitize_api_key_with_generic_pattern(self) -> None:
        text = "Key: abc123def456ghi789jkl012mno345pqr678"
        result = sanitize_api_key(text)
        self.assertEqual(result, "Key: [REDACTED_API_KEY]")

    def test_sanitize_api_key_preserves_safe_text(self) -> None:
        text = "This is a safe message with no keys"
        result = sanitize_api_key(text)
        self.assertEqual(result, text)

    def test_sanitize_api_key_handles_empty_text(self) -> None:
        result = sanitize_api_key("")
        self.assertEqual(result, "")

    def test_sanitize_api_key_handles_none_api_key(self) -> None:
        text = "Error message"
        result = sanitize_api_key(text, None)
        self.assertEqual(result, text)

    def test_sanitize_error_message(self) -> None:
        error = ValueError("API key AIzaSyABC123XYZ789 is invalid")
        api_key = "AIzaSyABC123XYZ789"
        result = sanitize_error_message(error, api_key)
        self.assertEqual(result, "API key [REDACTED_API_KEY] is invalid")

    def test_sanitize_error_message_without_key(self) -> None:
        error = ValueError("Generic error message")
        result = sanitize_error_message(error, None)
        self.assertEqual(result, "Generic error message")


if __name__ == "__main__":
    unittest.main()

# Made with Bob
