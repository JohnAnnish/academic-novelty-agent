import os
import unittest
from unittest.mock import patch
from tools import search_google_scholar


class CitationLinkTests(unittest.TestCase):
    @patch.dict(os.environ, {"SERPAPI_API_KEY": "test"})
    @patch("tools.GoogleSearch")
    def test_invalid_urls_are_omitted_without_truncation(self, search):
        search.return_value.get_dict.return_value = {"organic_results": [
            {"title": "Long", "link": "https://example.org/" + "a" * 1000},
            {"title": "Whitespace", "link": "https://example.org/a b"},
            {"title": "Valid", "link": "https://example.org/paper?doi=123"},
        ]}
        report = search_google_scholar.invoke({"query": "test"})
        self.assertEqual(report.count("Link: No Link"), 2)
        self.assertIn("Link: https://example.org/paper?doi=123", report)
