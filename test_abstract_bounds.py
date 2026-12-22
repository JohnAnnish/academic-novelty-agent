import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from api import app
from agent import run_agent
from validation import validate_abstract


class AbstractBoundsTests(unittest.TestCase):
    def test_valid_proposal_is_trimmed(self):
        self.assertEqual(validate_abstract("  Proposal  "), "Proposal")

    @patch("api.run_agent")
    def test_api_rejects_oversized_padded_proposal(self, run):
        response = TestClient(app).post("/analyze", json={"abstract": " " * 20000 + "private"})
        self.assertEqual(response.status_code, 422)
        self.assertNotIn("private", response.text)
        run.assert_not_called()

    @patch("agent.get_llm")
    def test_agent_rejects_overlong_proposal_before_provider(self, llm):
        with self.assertRaises(ValueError):
            run_agent("x" * 20001)
        llm.assert_not_called()
