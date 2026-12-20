import os
import unittest
from unittest.mock import patch

from tools import search_google_scholar


class ScholarRequestBoundTests(unittest.TestCase):
    @patch.dict(os.environ, {"SERPAPI_API_KEY": "test-key"})
    @patch("tools.GoogleSearch")
    def test_oversized_query_does_not_call_provider(self, search):
        result = search_google_scholar.invoke({"query": "x" * 501})
        self.assertIn("exceeds 500 characters", result)
        search.assert_not_called()

    @patch.dict(os.environ, {"SERPAPI_API_KEY": "test-key"})
    @patch("tools.GoogleSearch")
    def test_links_with_embedded_credentials_are_omitted(self, search):
        search.return_value.get_dict.return_value = {"organic_results": [
            {"title": "Paper A", "link": "https://user:password@example.org/paper"},
            {"title": "Paper B", "link": "https://example.org/other"},
        ]}
        result = search_google_scholar.invoke({"query": "machine learning"})
        self.assertIn("No Link", result)
        self.assertNotIn("password", result)
        self.assertIn("https://example.org/other", result)
