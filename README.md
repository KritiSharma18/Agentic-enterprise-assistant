# Agentic Enterprise Assistant

An IT Service Desk assistant that combines Retrieval-Augmented Generation (RAG)
over the ITC Annual Report 2025 with LLM function calling for mock actions
(tickets, software requests, meetings, password resets, ticket status).

## What it does

- **Answers questions** about the report, with page numbers.
- **Takes action** on requests such as "file a ticket for my broken VPN" by
  returning structured JSON. Actions are mocked; no live system is called.
- **Handles mixed requests** (a question plus an action) in one Gemini call.

## How it works

1. The report is split into page-tagged chunks (800 characters, 150 overlap),
   embedded with `all-MiniLM-L6-v2` and stored in a FAISS index.
2. For each query, the top 4 chunks are retrieved.
3. The chunks, query, chat history and tool schemas go to Gemini
   (`gemini-3.6-flash`).
4. Any tool call is run by a mock executor. The app returns the answer,
   retrieved pages and actions.

## Project structure

```
backend/
  app/rag/            PDF ingestion and FAISS retriever
  app/agent/          tool schemas and orchestrator
  app/api/            FastAPI routes
  app/core/           config
  app/data/           pre-built index
  app/main.py         FastAPI app
  streamlit_app.py    Streamlit demo
frontend/index.html   HTML chat UI (uses the FastAPI backend)
docs/architecture.md
tests/
```

## Setup

A pre-built index is included, so ingestion is not needed.

```bash
cd backend
pip install -r requirements.txt streamlit
export GEMINI_API_KEY=your_key      # PowerShell: $env:GEMINI_API_KEY="your_key"
```

**Streamlit demo** (put the key in `.streamlit/secrets.toml` if deploying):

```bash
streamlit run streamlit_app.py
```

**FastAPI + HTML UI:**

```bash
uvicorn app.main:app --reload --port 8000
```

Then open `frontend/index.html` in a browser.

## Rebuilding the index (optional)

See `backend/app/data/README.md`.

## Tests

From the repository root:

```bash
pip install pytest
python -m pytest tests/ -v
```

8 tests cover tool schemas, mock execution and chunking. They need no API key.

## Example queries

- "What is the revenue growth mentioned in the report?"
- "My laptop won't connect to the VPN, please file a ticket"
- "Schedule a meeting with HR to discuss my leave policy"

## Limitations

- One model call per query: tool results are not sent back to the model.
- Retrieval runs on every query, including action-only ones.
- Listed pages are all retrieved pages, not only those used in the answer.
- No lookup by page number.
- Ticket status is always "In Progress".
- Retrieval quality has not been formally evaluated.
