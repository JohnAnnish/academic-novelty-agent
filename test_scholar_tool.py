import unittest
from unittest.mock import patch

from tools import search_google_scholar


class ScholarToolTests(unittest.TestCase):
    @patch.dict("os.environ", {"SERPAPI_API_KEY": "synthetic-test-key"})
    @patch("tools.GoogleSearch")
    def test_provider_error_is_not_no_results(self, search):
        search.return_value.get_dict.return_value = {"error": "synthetic provider failure"}
        result = search_google_scholar.invoke({"query": "synthetic topic"})
        self.assertIn("unavailable", result)
        self.assertNotIn("synthetic provider failure", result)

    @patch.dict("os.environ", {"SERPAPI_API_KEY": "synthetic-test-key"})
    @patch("tools.GoogleSearch")
    def test_empty_results(self, search):
        search.return_value.get_dict.return_value = {"organic_results": []}
        self.assertIn("No academic papers", search_google_scholar.invoke({"query": "synthetic topic"}))

    @patch.dict("os.environ", {"SERPAPI_API_KEY": "synthetic-test-key"})
    @patch("tools.GoogleSearch")
    def test_blank_query_does_not_call_provider(self, search):
        self.assertIn("nonempty", search_google_scholar.invoke({"query": "  "}))
        search.assert_not_called()
