import unittest
from unittest.mock import patch
from langchain_core.messages import AIMessage, HumanMessage
from agent import run_agent


class FinalMessageTests(unittest.TestCase):
    @patch("agent.get_llm")
    @patch("agent.create_agent")
    def test_non_assistant_final_message_is_rejected(self, create, get_llm):
        create.return_value.invoke.return_value = {"messages": [HumanMessage(content="Not a report")]}
        with self.assertRaisesRegex(ValueError, "final report"):
            run_agent("Proposal")

    @patch("agent.get_llm")
    @patch("agent.create_agent")
    def test_pending_tool_call_is_rejected(self, create, get_llm):
        create.return_value.invoke.return_value = {"messages": [
            AIMessage(content="", tool_calls=[{"name": "search", "args": {}, "id": "1"}])
        ]}
        with self.assertRaisesRegex(ValueError, "final report"):
            run_agent("Proposal")
