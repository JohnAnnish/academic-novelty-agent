import os
import unittest
from unittest.mock import patch
from tools import search_google_scholar


class ScholarIntegrityTests(unittest.TestCase):
    @patch.dict(os.environ, {"SERPAPI_API_KEY": "test"})
    @patch("tools.GoogleSearch")
    def test_missing_list_is_not_empty_search(self, search):
        search.return_value.get_dict.return_value = {}
        self.assertIn("invalid result list", search_google_scholar.invoke({"query": "test"}))
        search.return_value.get_dict.return_value = {"organic_results": []}
        self.assertIn("No academic papers", search_google_scholar.invoke({"query": "test"}))

    @patch.dict(os.environ, {"SERPAPI_API_KEY": "test"})
    @patch("tools.GoogleSearch")
    def test_compatibility_titles_are_deduplicated(self, search):
        search.return_value.get_dict.return_value = {"organic_results": [
            {"title": "AI Study"}, {"title": "ＡＩ Study"}, {"title": "Other study"}
        ]}
        report = search_google_scholar.invoke({"query": "test"})
        self.assertEqual(report.count("Title:"), 2)
