"""Unit tests for project-specific chat guardrails."""
import sys
import types
import unittest

stub_rag = types.ModuleType("backend.rag.rag_chain")
stub_rag.query_rag = lambda question: {"answer": "stubbed", "sources": []}
sys.modules["backend.rag.rag_chain"] = stub_rag

from backend.agents.master_agent import process_message
from backend.memory.conversation_state import clear_session, get_or_create_session


class GuardrailTests(unittest.TestCase):
    def tearDown(self):
        clear_session("guardrail-test")

    def test_blocks_empty_messages(self):
        result = process_message("guardrail-test", "")
        self.assertEqual(result["stage"], "GREETING")
        self.assertIn("Please send a short message", result["response"])

    def test_blocks_profanity(self):
        result = process_message("guardrail-test", "This claim is fucking useless")
        self.assertEqual(result["stage"], "GREETING")
        self.assertIn("abusive language", result["response"])

    def test_blocks_irrelevant_topic_during_claim_collection(self):
        state = get_or_create_session("guardrail-test")
        state.stage = "COLLECT_CLAIM_DETAILS"

        result = process_message("guardrail-test", "Who won the cricket match yesterday?")
        self.assertEqual(result["stage"], "COLLECT_CLAIM_DETAILS")
        self.assertIn("insurance support only", result["response"])

    def test_allows_claim_details_during_collection(self):
        state = get_or_create_session("guardrail-test")
        state.stage = "COLLECT_CLAIM_DETAILS"

        result = process_message(
            "guardrail-test",
            (
                "Patient Rahul Verma, hospital Apollo Bangalore, admission 2026-03-01"
            ),
        )
        self.assertEqual(result["stage"], "COLLECT_CLAIM_DETAILS")
        self.assertIn("Got some details", result["response"])


if __name__ == "__main__":
    unittest.main()
