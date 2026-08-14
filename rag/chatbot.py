import streamlit as st
import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from rag.rag_chain import build_rag_chain, ask_question

st.set_page_config(page_title="Finance Tracker Assistant", page_icon="💰")
st.title("💰 Finance Tracker Assistant")
st.caption("Ask me anything about the Personal Finance Tracker application")

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "chain" not in st.session_state:
    with st.spinner("Loading knowledge base..."):
        st.session_state.chain = build_rag_chain()

# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("sources"):
            with st.expander("📚 Sources"):
                for i, src in enumerate(msg["sources"], 1):
                    st.text(f"Source {i}: {src[:150]}...")

# Sample questions
with st.sidebar:
    st.header("💡 Try these questions")
    sample_questions = [
        "How do I set a monthly budget?",
        "What account types are supported?",
        "What happens when I exceed my budget?",
        "How is the savings rate calculated?",
        "What transaction categories are available?",
        "Can I have multiple accounts?",
    ]
    for q in sample_questions:
        if st.button(q, key=q):
            st.session_state.pending_question = q

# Handle sidebar button clicks
if "pending_question" in st.session_state:
    question = st.session_state.pending_question
    del st.session_state.pending_question
    st.session_state.messages.append({"role": "user", "content": question})

    with st.chat_message("assistant"):
        with st.spinner("Searching the manual..."):
            result = ask_question(question, st.session_state.chain)
        st.markdown(result["answer"])
        if result["sources"]:
            with st.expander("📚 Sources"):
                for i, src in enumerate(result["sources"], 1):
                    st.text(f"Source {i}: {src[:150]}...")

    st.session_state.messages.append({
        "role": "assistant",
        "content": result["answer"],
        "sources": result["sources"]
    })
    st.rerun()

# Chat input
if question := st.chat_input("Ask about the Finance Tracker..."):
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Searching the manual..."):
            result = ask_question(question, st.session_state.chain)
        st.markdown(result["answer"])
        if result["sources"]:
            with st.expander("📚 Sources"):
                for i, src in enumerate(result["sources"], 1):
                    st.text(f"Source {i}: {src[:150]}...")

    st.session_state.messages.append({
        "role": "assistant",
        "content": result["answer"],
        "sources": result["sources"]
    })