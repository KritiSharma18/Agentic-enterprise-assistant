# Architecture

## Agent workflow

```mermaid
flowchart TD
    A[Employee query] --> B[Claude orchestrator<br/>system prompt + tool definitions]
    B --> C{Needs KB info?}
    B --> D{Needs an action?}
    C -->|yes| E[RAG retrieval<br/>FAISS + MiniLM embeddings]
    E --> F[HCLTech Annual Report<br/>chunked by page]
    F --> G[Context injected into prompt<br/>with page-tagged chunks]
    D -->|yes| H[Claude selects a tool<br/>function calling]
    H --> I[Mock executor<br/>generates structured JSON]
    G --> J[Claude drafts answer<br/>cites page numbers]
    I --> J
    J --> K[Chat dashboard<br/>shows answer + citations + action card]
```

## Technical stack

| Layer | Choice | Why |
|---|---|---|
| LLM | Claude (Anthropic API) | Native function calling / tool use, strong instruction following for citation formatting |
| Embeddings | `sentence-transformers/all-MiniLM-L6-v2` | Small (~80MB), CPU-only, fast enough for a live demo, no local GPU or large storage needed |
| Vector store | FAISS (`IndexFlatIP`) | Exact cosine similarity search, trivial to set up locally, no external DB dependency |
| PDF parsing | PyMuPDF (`fitz`) | Reliable per-page text extraction, needed to preserve page numbers for citations |
| Backend | FastAPI | Async, typed, auto-generates OpenAPI docs, easy to demo live |
| Frontend | Single-file HTML/CSS/JS | No build step required for the offline hackathon demo; talks to the backend over `/api` |

## Why this satisfies the judging tests

**"Chat with PDF" test** — every chunk retains its source page number at ingestion
time (`app/rag/ingest.py`). The retriever returns `{text, page, source}` for each
match, and the system prompt instructs Claude to cite `(p. X)` inline. The
`/api/chat` response also returns a structured `citations` list so the dashboard
can render page tags even if the model forgets to cite inline.

**"Action" test** — every mock action is defined as an Anthropic tool schema in
`app/agent/tools.py`. When Claude calls a tool, `mock_execute()` returns a
structured JSON object with a `reference_id`, `timestamp`, and echoed `input` —
this is the "valid Structured JSON output" the problem statement asks for, with
no live backend call required.

## Data flow for a mixed query

Example: *"What's HCLTech's revenue growth, and can you also file a ticket for
my broken monitor?"*

1. Orchestrator receives the query, retrieves top-4 chunks from the report for
   context.
2. Claude's first turn returns both a text answer citing the revenue figure and
   a `tool_use` block for `create_ticket`.
3. The backend executes the mock tool call and appends the JSON result as a
   `tool_result` message.
4. A follow-up turn lets Claude summarize the ticket confirmation in natural
   language.
5. The API returns `{answer, citations, actions}` — the dashboard renders the
   text bubble, page-citation tags, and an action card with the raw JSON.
