# agent/tools.py
# This module contains 5 LangChain tools that wrap the Phase 1 API endpoints
# Each tool is decorated with @tool and handles API calls with error handling

import json
import os

import requests
import structlog
from dotenv import load_dotenv
from langchain.tools import tool
from opentelemetry import trace

# Load environment variables
load_dotenv()

# Configure structured logging
logger = structlog.get_logger()

# Initialize OpenTelemetry tracer
tracer = trace.get_tracer("poc-02-agent.tools")

# Base URL for the Phase 1 API
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
JWT_TOKEN = os.getenv("API_JWT_TOKEN", "")

def _get_headers():
    """Generate authorization headers for API requests"""
    return {"Authorization": f"Bearer {JWT_TOKEN}"}

def _format_currency(amount: float) -> str:
    """Format amount as Indian Rupees"""
    return f"₹{amount:,.2f}"

def _api_get(path: str) -> dict:
    """
    Make a GET request to the Phase 1 API with comprehensive error handling.
    Returns the JSON response or an error dict.
    """
    with tracer.start_as_current_span("api.call") as span:
        span.set_attribute("path", path)
        try:
            resp = requests.get(
                f"{API_BASE_URL}{path}",
                headers=_get_headers(),
                timeout=10
            )
            span.set_attribute("status_code", resp.status_code)
            if resp.status_code == 404:
                return {"error": "not_found", "message": f"Resource not found: {path}"}
            resp.raise_for_status()
            return resp.json()
        except requests.exceptions.ConnectionError:
            return {"error": "unavailable", "message": "Finance API service unavailable. Please ensure the backend is running."}
        except requests.exceptions.Timeout:
            return {"error": "timeout", "message": "Request timed out. Try again later."}
        except Exception as e:
            return {"error": "unknown", "message": str(e)}

@tool
def get_budget_status(input: str = "") -> str:
    """
    Use this when the user asks about budgets, spending limits, whether they are over or under budget for any category,
    or wants to see budget utilization. Returns all budgets with current spending and remaining amounts.
    """
    with tracer.start_as_current_span("agent.tool_call") as span:
        span.set_attribute("tool", "get_budget_status")
        span.set_attribute("poc_id", "POC-02")
        span.set_attribute("phase", 3)

        data = _api_get("/budgets")

        if "error" in data:
            return f"Could not retrieve budget data: {data['message']}"

        if not data:
            return "No budgets have been configured. Use the Budget section to set monthly spending limits."

        budgets = data if isinstance(data, list) else data.get("items", [])
        if not budgets:
            return "No budgets configured for any category this month."

        lines = ["**Current Budget Status:**\n"]
        for b in budgets:
            category = b.get("category", "unknown")
            limit = b.get("monthly_limit", 0)
            spent = b.get("spent", 0)
            remaining = b.get("remaining", limit - spent)
            utilization = b.get("utilization_percent", (spent / limit * 100) if limit > 0 else 0)
            has_alert = b.get("has_alert", False)

            status_icon = "🔴" if utilization >= 100 else "🟠" if utilization >= 80 else "🟢"
            alert_note = " ⚠️ ALERT TRIGGERED" if has_alert else ""

            lines.append(
                f"{status_icon} **{category.title()}**: Spent {_format_currency(spent)} of "
                f"{_format_currency(limit)} ({utilization:.1f}% used) — "
                f"{_format_currency(remaining)} remaining{alert_note}"
            )

        result = "\n".join(lines)
        logger.info("tool_executed", tool="get_budget_status", poc_id="POC-02", phase=3)
        from agent.summarizer import _summarize_if_long
        return _summarize_if_long(result)

@tool
def get_dashboard_summary(input: str = "") -> str:
    """
    Use this when the user asks about their total balance, monthly income, monthly expenses,
    savings rate, or top spending categories. Returns the financial dashboard overview.
    """
    with tracer.start_as_current_span("agent.tool_call") as span:
        span.set_attribute("tool", "get_dashboard_summary")
        span.set_attribute("poc_id", "POC-02")
        span.set_attribute("phase", 3)

        data = _api_get("/dashboard/summary")

        if "error" in data:
            return f"Could not retrieve dashboard data: {data['message']}"

        income_vs_expense = data.get("income_vs_expense", {})
        spending_by_category = data.get("spending_by_category", [])

        total_balance = income_vs_expense.get("net_cash_flow", 0)
        monthly_income = income_vs_expense.get("income", 0)
        monthly_expenses = income_vs_expense.get("expense", 0)
        savings_rate = income_vs_expense.get("savings_rate_pct", 0)

        top_cat_str = ", ".join(
            [f"{c['category']} ({_format_currency(c['total'])})" for c in spending_by_category[:3]]
        ) if spending_by_category else "No spending recorded"

        summary = f"""**Financial Dashboard Summary:**
- Total Balance (all accounts): {_format_currency(total_balance)}
- Monthly Income: {_format_currency(monthly_income)}
- Monthly Expenses: {_format_currency(monthly_expenses)}
- Savings Rate: {savings_rate:.1f}%
- Top Spending Categories: {top_cat_str}"""

        logger.info("tool_executed", tool="get_dashboard_summary", poc_id="POC-02", phase=3)
        return summary

@tool
def get_account_summary(account_id: str) -> str:
    """
    Use this when the user asks about a specific account's details, balance, spending breakdown by category,
    or monthly spending trend. Input: account ID as a string (e.g., '1').
    """
    with tracer.start_as_current_span("agent.tool_call") as span:
        span.set_attribute("tool", "get_account_summary")
        span.set_attribute("account_id", account_id)
        span.set_attribute("poc_id", "POC-02")
        span.set_attribute("phase", 3)

        data = _api_get(f"/accounts/{account_id}/summary")

        if "error" in data:
            if data["error"] == "not_found":
                return f"Account {account_id} not found. Please verify the account ID."
            return f"Could not retrieve account summary: {data['message']}"

        total_credit = data.get("total_credit", 0)
        total_debit = data.get("total_debit", 0)
        balance = data.get("balance", 0)
        spending = data.get("spending_by_category", {})

        spending_lines = [
            f"  - {cat.title()}: {_format_currency(amt)}"
            for cat, amt in sorted(spending.items(), key=lambda x: x[1], reverse=True)
        ] if spending else ["  - No spending recorded"]

        result = f"""**Account {account_id} Summary:**
- Current Balance: {_format_currency(balance)}
- Total Credits (income): {_format_currency(total_credit)}
- Total Debits (expenses): {_format_currency(total_debit)}
- Spending by Category:
{chr(10).join(spending_lines)}"""

        logger.info("tool_executed", tool="get_account_summary", account_id=account_id, poc_id="POC-02", phase=3)
        from agent.summarizer import _summarize_if_long
        return _summarize_if_long(result)

@tool
def get_transactions(input: str) -> str:
    """
    Use this when the user asks to see transactions, filter by category/date/type,
    or wants to analyze recent spending. Input: a JSON string with optional filters:
    {"account_id": 1, "category": "food", "date_from": "2026-06-01", "date_to": "2026-06-30", "type": "debit"}
    """
    with tracer.start_as_current_span("agent.tool_call") as span:
        span.set_attribute("tool", "get_transactions")
        span.set_attribute("poc_id", "POC-02")
        span.set_attribute("phase", 3)

        try:
            filters = json.loads(input) if input.strip().startswith("{") else {}
        except Exception:
            filters = {}

        params = []
        for key in ["account_id", "category", "date_from", "date_to", "type"]:
            if key in filters and filters[key]:
                params.append(f"{key}={filters[key]}")

        query_string = "&".join(params)
        path = f"/transactions?{query_string}" if query_string else "/transactions"

        data = _api_get(path)

        if "error" in data:
            return f"Could not retrieve transactions: {data['message']}"

        items = data if isinstance(data, list) else data.get("items", [])

        if not items:
            return "No transactions found matching the specified filters."

        lines = [f"**Found {len(items)} transaction(s):**\n"]
        for t in items[:10]:
            txn_type = "💸 Debit" if t.get("type") == "debit" else "💰 Credit"
            lines.append(
                f"- {t.get('transaction_date')} | {txn_type} | "
                f"{_format_currency(t.get('amount', 0))} | "
                f"{t.get('category', 'N/A').title()} | "
                f"{t.get('description', '')[:50]}"
            )

        if len(items) > 10:
            lines.append(f"\n... and {len(items) - 10} more transactions.")

        logger.info("tool_executed", tool="get_transactions", filter_count=len(filters), poc_id="POC-02", phase=3)
        from agent.summarizer import _summarize_if_long
        return _summarize_if_long("\n".join(lines))

@tool
def search_finance_policy(question: str) -> str:
    """
    Use this when the user asks how something works in the Finance Tracker app,
    about transaction categories, how to set budgets, how alerts work, or wants
    financial advice and best practices. Searches the user manual using RAG.
    """
    with tracer.start_as_current_span("agent.tool_call") as span:
        span.set_attribute("tool", "search_finance_policy")
        span.set_attribute("question", question[:100])
        span.set_attribute("poc_id", "POC-02")
        span.set_attribute("phase", 3)

        from rag.rag_chain import build_rag_chain, ask_question
        chain = build_rag_chain()
        result = ask_question(question, chain)

        answer = result.get("answer", "No answer found.")
        logger.info("tool_executed", tool="search_finance_policy", poc_id="POC-02", phase=3)
        return answer