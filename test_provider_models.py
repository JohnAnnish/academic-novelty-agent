import os
import unittest
from unittest.mock import patch
import agent


class ProviderModelTests(unittest.TestCase):
    @patch.dict(os.environ, {"OPENAI_API_KEY": "test", "OPENAI_MODEL": " custom-openai "}, clear=True)
    @patch("agent.ChatOpenAI")
    def test_openai_override(self, provider):
        agent.get_llm()
        self.assertEqual(provider.call_args.kwargs["model"], "custom-openai")

    @patch.dict(os.environ, {"OPENAI_API_KEY": " ", "GOOGLE_API_KEY": "test", "GOOGLE_MODEL": "custom-google"}, clear=True)
    @patch("agent.ChatGoogleGenerativeAI")
    def test_google_override_with_blank_openai_key(self, provider):
        agent.get_llm()
        self.assertEqual(provider.call_args.kwargs["model"], "custom-google")
