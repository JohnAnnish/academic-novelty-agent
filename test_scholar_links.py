import unittest
from unittest.mock import patch
from tools import search_google_scholar

class ScholarLinkTests(unittest.TestCase):
    @patch.dict('os.environ', {'SERPAPI_API_KEY':'test'})
    @patch('tools.GoogleSearch')
    def test_non_web_links_omitted(self, search):
        search.return_value.get_dict.return_value = {'organic_results':[{'title':'A','link':'javascript:alert(1)'},{'title':'B','link':'https://example.org/paper'}]}
        result = search_google_scholar.invoke({'query':'topic'})
        self.assertNotIn('javascript:', result)
        self.assertIn('https://example.org/paper', result)
