# agent/summarizer.py
# This module is responsible for summarizing long API responses

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_classic.chains.summarize import load_summarize_chain
from langchain_core.documents import Document
import os
from opentelemetry import trace

# Get a tracer for OpenTelemetry tracing
tracer = trace.get_tracer("poc-02-agent.summarizer")

# Region bound - Traces above this region will end (unless they are ended programmatically)
# Current phase (poc_id) of the trace.
current_span_region = "agent.summarize"

def summarize_text(text: str) -> str:
    """
    Summarize long text using Gemini. Returns original if under 2000 chars.
    This prevents bloating context windows with unnecessarily long responses.
    """
    with tracer.start_as_current_span("summarizer.summarize") as span:
        span.set_attribute("input_length", len(text))

        if len(text) <= 2000:
            return text

        # Initialize the LLM for summarization
        llm = ChatGoogleGenerativeAI(
            model="gemini-3.5-flash",
            google_api_key=os.getenv("GOOGLE_API_KEY"),
            temperature=0
        )

        # Convert text to documents for the summarization chain
        docs = [Document(page_content=text)]
        chain = load_summarize_chain(llm, chain_type="stuff")
        summary = chain.run(docs)

        span.set_attribute("output_length", len(summary))
        return summary

def _summarize_if_long(text: str) -> str:
    """
    Helper function used by tools - compresses responses >2000 chars
    Only summarize if the response exceeds the threshold
    """
    if len(text) <= 2000:
        return text
    return summarize_text(text)