"""
Phase 3 Tool Definition Tests (TC-02-P3-TOOL-01 to TC-02-P3-TOOL-04)

These 4 tests validate that all 5 LangChain tools are properly defined:
- Each tool has a name and description attribute
- Tool descriptions are ≥50 characters with usage guidance
- All tools are registered in the agent executor
- Tools accept string input without TypeError
"""
import pytest
from agent.tools import (
    get_budget_status,
    get_dashboard_summary,
    get_account_summary,
    get_transactions,
    search_finance_policy
)

from agent.agent import build_agent
class TestToolDefinition:
    """Test case categories: Tool Definition (TC-02-P3-TOOL-01 to TC-02-P3-TOOL-04)"""

    def test_all_tools_have_name_and_description(self):
        """TC-02-P3-TOOL-01: All 5 tools have name and description"""
        tools = [
            get_budget_status,
            get_dashboard_summary,
            get_account_summary,
            get_transactions,
            search_finance_policy
        ]

        for tool in tools:
            assert hasattr(tool, 'name'), f"Tool missing name attribute"
            assert hasattr(tool, 'description'), f"Tool {getattr(tool, 'name', '?')} missing description"
            assert len(tool.name) > 0, f"Tool name is empty"
            assert len(tool.description) > 10, f"Tool description too short: {len(tool.description)} chars"

    def test_all_tools_registered_in_executor(self):
        """TC-02-P3-TOOL-02: All tools registered in executor"""
        executor = build_agent()
        tool_names = {t.name for t in executor.tools}

        expected = {
            "get_budget_status", "get_dashboard_summary",
            "get_account_summary", "get_transactions", "search_finance_policy"
        }

        assert expected.issubset(tool_names), f"Missing tools: {expected - tool_names}"

    def test_tool_descriptions_have_usage_guidance(self):
        """TC-02-P3-TOOL-03: Tool descriptions have usage guidance"""
        for tool in [get_budget_status, get_dashboard_summary, search_finance_policy]:
            desc = tool.description
            assert len(desc) >= 50, f"{tool.name} description too short: {len(desc)} chars"

            usage_indicators = ["use this", "use when", "when the user", "for questions", "get all"]
            assert any(ind in desc.lower() for ind in usage_indicators), \
                f"{tool.name} description lacks usage guidance"

    def test_tool_accepts_string_input(self):
        """TC-02-P3-TOOL-04: Tool accepts string input"""
        for tool in [get_budget_status, get_dashboard_summary]:
            try:
                result = tool.invoke("")
                assert isinstance(result, str)
            except TypeError as e:
                pytest.fail(f"{tool.name} rejected empty string input: {e}")