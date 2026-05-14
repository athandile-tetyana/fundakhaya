import unittest

from a2a_server.agent_card import build_agent_card


class A2AAgentCardTests(unittest.TestCase):
    def test_agent_card_has_expected_structure(self) -> None:
        card = build_agent_card("http://127.0.0.1:8010")

        self.assertEqual(card["name"], "FundaKhaya")
        self.assertEqual(card["url"], "http://127.0.0.1:8010/a2a/execute")
        self.assertEqual(card["protocolVersion"], "1.0")
        self.assertEqual(len(card["skills"]), 5)

        skill_ids = {skill["id"] for skill in card["skills"]}
        self.assertEqual(
            skill_ids,
            {
                "explain_notes",
                "summarize_notes",
                "generate_quiz",
                "generate_flashcards",
                "generate_learning_mode",
            },
        )

