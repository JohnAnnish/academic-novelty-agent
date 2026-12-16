import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from api import app


class NoveltyApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    @patch("api.run_agent")
    def test_plain_text_report(self, agent):
        agent.return_value = "  ## Report  "
        response = self.client.post("/analyze", json={"abstract": "  Proposal  "})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "success", "report": "## Report"})
        agent.assert_called_once_with("Proposal")

    @patch("api.run_agent")
    def test_report_blocks_exclude_non_text(self, agent):
        agent.return_value = [
            {"type": "reasoning", "text": "internal"},
            {"type": "text", "text": "First"},
            "Second",
            {"type": "tool_call", "text": "metadata"},
        ]
        response = self.client.post("/analyze", json={"abstract": "Proposal"})
        self.assertEqual(response.json()["report"], "First\n\nSecond")

    @patch("api.run_agent")
    def test_empty_report_is_provider_failure(self, agent):
        agent.return_value = [{"type": "reasoning", "text": "internal"}]
        response = self.client.post("/analyze", json={"abstract": "Proposal"})
        self.assertEqual(response.status_code, 502)
        self.assertNotIn("internal", response.text)

    @patch("api.run_agent")
    def test_blank_abstract_rejected(self, agent):
        response = self.client.post("/analyze", json={"abstract": "   "})
        self.assertEqual(response.status_code, 422)
        agent.assert_not_called()
