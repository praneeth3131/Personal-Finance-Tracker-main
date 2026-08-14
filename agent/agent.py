# agent/agent.py
# This module builds the ReAct agent executor with system prompt, LangChain tools, and LangSmith tracing

import os
import structlog
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_classic.agents import create_react_agent, AgentExecutor
from langchain_core.prompts import PromptTemplate
from langsmith import traceable
from opentelemetry import trace
from dotenv import load_dotenv

from agent.tools import (
    get_budget_status,
    get_dashboard_summary,
    get_account_summary,
    get_transactions,
    search_finance_policy
)
from agent.prompts import FINANCE_AGENT_SYSTEM_PROMPT

# Load environment variables
load_dotenv()

if not os.getenv("API_JWT_TOKEN"):
    raise RuntimeError("⚠️  API_JWT_TOKEN is missing in .env")

# Configure structured logging
logger = structlog.get_logger()

# Initialize OpenTelemetry tracer
tracer = trace.get_tracer("poc-02-agent")

# List of all available tools for the agent
TOOLS = [
    get_budget_status,
    get_dashboard_summary,
    get_account_summary,
    get_transactions,
    search_finance_policy
]

# ReAct prompt template that includes the system prompt and tool usage format
REACT_PROMPT = PromptTemplate.from_template(
    FINANCE_AGENT_SYSTEM_PROMPT + """

Tools available:
{tools}

Tool names: {tool_names}

Use the following format:
Question: the user's question
Thought: consider which tool to use
Action: the tool name
Action Input: the tool input
Observation: the tool output
... (repeat Thought/Action/Action Input/Observation as needed)
Thought: I now know the final answer
Final Answer: the complete answer with financial data

Question: {input}
Thought: {agent_scratchpad}"""
)

def build_agent() -> AgentExecutor:
    """
    Build and return a ReAct AgentExecutor with all 5 financial tools.
    Uses Gemini 2.0 Flash as the LLM.
    """
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.0-flash",
        google_api_key=os.getenv("GOOGLE_API_KEY"),
        temperature=0
    )

    agent = create_react_agent(llm=llm, tools=TOOLS, prompt=REACT_PROMPT)
    executor = AgentExecutor(
        agent=agent,
        tools=TOOLS,
        verbose=True,
        return_intermediate_steps=True,
        max_iterations=6,
        handle_parsing_errors=True
    )
    return executor

@traceable(name="finance_agent_query", project_name="AI-Readiness-POC-02-P3")
def run_agent(question: str, executor: AgentExecutor) -> dict:
    """
    Execute the agent with a user question and return the result.
    Decorated with @traceable for LangSmith tracing.
    """
    with tracer.start_as_current_span("agent.execute") as span:
        span.set_attribute("question", question[:100])
        span.set_attribute("poc_id", "POC-02")
        span.set_attribute("phase", 3)

        logger.info("agent_query_received",
                    question=question[:80],
                    poc_id="POC-02",
                    phase=3)

        result = executor.invoke({"input": question})

        steps = result.get("intermediate_steps", [])
        span.set_attribute("tool_calls_count", len(steps))

        logger.info("agent_query_completed",
                    tool_calls=len(steps),
                    output_length=len(result.get("output", "")),
                    poc_id="POC-02",
                    phase=3)

        return result