import unittest

from fundakhaya.gemma_client import _extract_text


class _Part:
    def __init__(self, text: str | None) -> None:
        self.text = text


class _Content:
    def __init__(self, parts) -> None:
        self.parts = parts


class _Candidate:
    def __init__(self, content) -> None:
        self.content = content


class _ResponseWithText:
    def __init__(self, text: str) -> None:
        self.text = text


class _ResponseWithRaisingText:
    @property
    def text(self):
        raise ValueError("quick accessor failure")

    def __init__(self) -> None:
        self.candidates = [
            _Candidate(_Content([_Part(None), _Part("Answer from candidates")]))
        ]


class _EmptyResponse:
    text = None
    candidates = []


class GemmaClientTextExtractionTests(unittest.TestCase):
    def test_extract_text_prefers_quick_text(self) -> None:
        response = _ResponseWithText("  Quick output  ")
        self.assertEqual(_extract_text(response), "Quick output")

    def test_extract_text_falls_back_to_candidate_parts(self) -> None:
        response = _ResponseWithRaisingText()
        self.assertEqual(_extract_text(response), "Answer from candidates")

    def test_extract_text_raises_when_no_text_available(self) -> None:
        with self.assertRaises(RuntimeError):
            _extract_text(_EmptyResponse())


if __name__ == "__main__":
    unittest.main()
