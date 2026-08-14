"""
Phase 3 Tool Execution Tests (TC-02-P3-EXEC-01 to TC-02-P3-EXEC-06)

These 6 tests validate that each tool:
- Returns the expected metrics / fields
- Handles API 404s and unavailability gracefully

Tests marked with `running_api` require the Phase 1 API to be running at localhost:8000.
Run without the API using:
    pytest tests/phase3/test_tool_execution.py -v -k "not running_api"
"""
import os
import pytest
import requests

from agent.tools import (
    get_dashboard_summary,
    get_budget_status,
    get_transactions,
    get_account_summary,
    search_finance_policy
)

# ── Fixture: skip tests if Phase 1 API is not running ──────────────────────────
@pytest.fixture
def running_api():
    """Skip tests if Phase 1 API is not reachable."""
    try:
        resp = requests.get(
            "http://localhost:8000/api/v1/dashboard/summary",
            headers={"Authorization": f"Bearer {os.getenv('API_JWT_TOKEN', '')}"},
            timeout=3
        )
        if resp.status_code not in [200, 401]:
            pytest.skip("Phase 1 API not running")
    except Exception:
        pytest.skip("Phase 1 API not running")


class TestToolExecution:
    """Test case categories: Tool Execution (TC-02-P3-EXEC-01 to TC-02-P3-EXEC-06)"""

    def test_dashboard_summary_returns_key_metrics(self, running_api):
        """TC-02-P3-EXEC-01: get_dashboard_summary returns balance and savings rate"""
        result = get_dashboard_summary.invoke("")

        assert isinstance(result, str)
        assert len(result) > 20
        assert any(term in result.lower() for term in [
            "balance", "income", "expense", "savings", "₹", "monthly"
        ])

    def test_budget_status_returns_utilization(self, running_api):
        """TC-02-P3-EXEC-02: get_budget_status returns category utilization"""
        result = get_budget_status.invoke("")

        assert isinstance(result, str)
        assert len(result) > 0
        assert any(term in result.lower() for term in [
            "budget", "category", "no budget", "configured", "₹", "%"
        ])

    def test_get_transactions_returns_list(self, running_api):
        """TC-02-P3-EXEC-03: get_transactions returns transaction list"""
        result = get_transactions.invoke('{"category": "food"}')

        assert isinstance(result, str)
        assert len(result) > 0
        assert any(term in result.lower() for term in [
            "transaction", "debit", "credit", "food", "no transactions", "₹"
        ])

    def test_search_finance_policy_returns_manual_content(self):
        """TC-02-P3-EXEC-04: search_finance_policy returns manual content"""
        result = search_finance_policy.invoke("What account types are supported?")

        assert isinstance(result, str)
        assert len(result) > 20
        assert any(t in result.lower() for t in ["savings", "checking", "credit", "account"])

    def test_tool_handles_404_gracefully(self, running_api):
        """TC-02-P3-EXEC-05: Tool handles 404 gracefully"""
        result = get_account_summary.invoke("99999")

        assert isinstance(result, str)
        assert any(phrase in result.lower() for phrase in [
            "not found", "error", "account 99999", "could not"
        ])

    def test_tool_handles_api_unavailable(self, monkeypatch):
        """TC-02-P3-EXEC-06: Tool handles API unavailable gracefully"""
        monkeypatch.setenv("API_BASE_URL", "http://localhost:9999/api/v1")

        import importlib
        import agent.tools as tools
        importlib.reload(tools)

        result = tools.get_dashboard_summary.invoke("")

        assert isinstance(result, str)
        assert any(phrase in result.lower() for phrase in [
            "unavailable", "error", "connection", "could not"
        ])