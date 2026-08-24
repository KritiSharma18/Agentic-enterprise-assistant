"""
Streamlit demo app for the Agentic Enterprise Assistant.

Run locally:   streamlit run streamlit_app.py
Deploy:        push to GitHub, then deploy via share.streamlit.io
                (set GEMINI_API_KEY under Advanced settings > Secrets)
"""
import os
import sys

import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if "GEMINI_API_KEY" in st.secrets:
    os.environ["GEMINI_API_KEY"] = st.secrets["GEMINI_API_KEY"]

from app.agent.orchestrator import AgentOrchestrator  # noqa: E402

st.set_page_config(
    page_title="Agentic Enterprise Assistant",
    page_icon="🧭",
    layout="centered",
)

st.title("🧭 Agentic Enterprise Assistant")
st.caption(
    "RAG over a company annual report + function-calling for mock IT Service "
    "Desk actions (tickets, meetings, password resets)."
)


@st.cache_resource(show_spinner="Loading agent (embeddings + index)...")
def load_agent():
    return AgentOrchestrator()


try:
    agent = load_agent()
    index_ready = agent.retriever is not None
except Exception as e:
    st.error(f"Failed to initialize the agent: {e}")
    st.stop()

if not index_ready:
    st.warning(
        "No document index found. Run ingestion first: "
        "`python -m app.rag.ingest --pdf app/data/your_report.pdf`"
    )

with st.sidebar:
    st.subheader("Available actions")
    st.markdown(
        "- `create_ticket`\n"
        "- `request_software`\n"
        "- `schedule_meeting`\n"
        "- `check_ticket_status`\n"
        "- `reset_password`"
    )
    st.subheader("Try asking")
    st.markdown(
        "- *What was the revenue growth this year?*\n"
        "- *File a ticket, my laptop battery drains too fast*\n"
        "- *Schedule a meeting with HR about leave policy*"
    )

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("citations"):
            pages = sorted({c["page"] for c in msg["citations"]})
            st.caption("Cited pages: " + ", ".join(f"p.{p}" for p in pages))
        if msg.get("actions"):
            for a in msg["actions"]:
                with st.expander(f"⚙ Action: {a['tool']}  ·  #{a['result']['reference_id']}"):
                    st.json(a["result"])

if prompt := st.chat_input("Ask a question or request an action..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    history = [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state.messages[:-1]
    ]

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                result = agent.handle_query(prompt, history)
            except Exception as e:
                st.error(f"Error: {e}")
                st.stop()

        st.markdown(result["answer"] or "_(no text response — see action below)_")

        if result.get("citations"):
            pages = sorted({c["page"] for c in result["citations"]})
            st.caption("Cited pages: " + ", ".join(f"p.{p}" for p in pages))

        if result.get("actions"):
            for a in result["actions"]:
                with st.expander(f"⚙ Action: {a['tool']}  ·  #{a['result']['reference_id']}"):
                    st.json(a["result"])

    st.session_state.messages.append({
        "role": "assistant",
        "content": result["answer"],
        "citations": result.get("citations", []),
        "actions": result.get("actions", []),
    })