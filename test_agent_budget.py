import unittest
from unittest.mock import patch
from langchain_core.messages import AIMessage

import agent


class AgentBudgetTests(unittest.TestCase):
    @patch.object(agent, "get_llm")
    @patch.object(agent, "create_agent")
    def test_agent_invocation_has_explicit_step_budget(self, create_agent, get_llm):
        executor = create_agent.return_value
        executor.invoke.return_value = {"messages": [AIMessage(content="Report")]}
        self.assertEqual(agent.run_agent("Research proposal"), "Report")
        args, kwargs = executor.invoke.call_args
        self.assertEqual(args[0]["messages"][0].content, "Research proposal")
        self.assertEqual(kwargs["config"], {"recursion_limit": agent.AGENT_RECURSION_LIMIT})
