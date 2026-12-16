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

    @patch.dict("os.environ", {"SERPAPI_API_KEY": "synthetic-test-key"})
    @patch("tools.GoogleSearch")
    def test_malformed_records_do_not_hide_valid_papers(self, search):
        search.return_value.get_dict.return_value = {"organic_results": [
            None, {"title": " "},
            {"title": "Valid paper", "publication_info": "bad metadata",
             "snippet": "x" * 3000},
        ]}
        result = search_google_scholar.invoke({"query": "test topic"})
        self.assertIn("Valid paper", result)
        self.assertIn("No Authors", result)
        self.assertNotIn("x" * 2001, result)

    @patch.dict("os.environ", {"SERPAPI_API_KEY": "synthetic-test-key"})
    @patch("tools.GoogleSearch")
    def test_invalid_result_list_is_provider_failure(self, search):
        search.return_value.get_dict.return_value = {"organic_results": None}
        result = search_google_scholar.invoke({"query": "test topic"})
        self.assertIn("unavailable", result)
        self.assertNotIn("No academic papers", result)

    @patch.dict("os.environ", {"SERPAPI_API_KEY": "synthetic-test-key"})
    @patch("tools.GoogleSearch")
    def test_only_first_five_readable_records_are_returned(self, search):
        search.return_value.get_dict.return_value = {"organic_results": [
            {"title": f"Paper {i}"} for i in range(8)
        ]}
        result = search_google_scholar.invoke({"query": "test topic"})
        self.assertEqual(result.count("Title:"), 5)
        self.assertNotIn("Paper 5", result)
