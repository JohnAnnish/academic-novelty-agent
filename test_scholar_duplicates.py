import unittest
from unittest.mock import patch
from tools import search_google_scholar

class ScholarDuplicateTests(unittest.TestCase):
    @patch.dict('os.environ', {'SERPAPI_API_KEY': 'test'})
    @patch('tools.GoogleSearch')
    def test_duplicate_titles(self, search):
        search.return_value.get_dict.return_value = {'organic_results': [{'title':'Paper A'}, {'title':' paper  a '}, {'title':'Paper B'}]}
        result = search_google_scholar.invoke({'query':'topic'})
        self.assertEqual(result.count('Title:'), 2)
