import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from api import app


class ResearchPrivacyTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    @patch("api.run_agent")
    def test_invalid_abstract_not_echoed(self, agent):
        secret = "UNPUBLISHED-TEST-" + "x" * 20000
        response = self.client.post("/analyze", json={"abstract": secret})
        self.assertEqual(response.status_code, 422)
        self.assertNotIn("UNPUBLISHED-TEST-", response.text)
        self.assertEqual(response.headers["cache-control"], "no-store")
        agent.assert_not_called()

    @patch("api.run_agent", return_value="Synthetic report")
    def test_success_not_cacheable(self, agent):
        response = self.client.post("/analyze", json={"abstract": "Synthetic proposal"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["cache-control"], "no-store")

    @patch("api.run_agent", side_effect=RuntimeError("Sensitive error"))
    def test_provider_failure_not_cacheable(self, agent):
        response = self.client.post("/analyze", json={"abstract": "Synthetic proposal"})
        self.assertEqual(response.status_code, 502)
        self.assertEqual(response.headers["cache-control"], "no-store")
        self.assertNotIn("Sensitive error", response.text)
