# Preliminary Round Submission — Concept Proposal

**Event:** Kshitij 2026 · NLP Challenge (Language Wizards)
**Target domain:** IT Service Desk

## 1. Technical architecture

- **LLM:** Claude (Anthropic API), used for both retrieval-augmented answering
  and function calling.
- **Vector database:** FAISS (`IndexFlatIP`, exact cosine similarity).
- **Embedding model:** `sentence-transformers/all-MiniLM-L6-v2` — chosen for a
  small footprint and CPU-only inference so the project runs on a standard
  laptop with no local GPU or heavy storage requirement.
- **Backend:** FastAPI serving `/api/chat` and `/api/status`.
- **Frontend:** Static HTML/CSS/JS chat dashboard, no build step.

See `docs/architecture.md` for the full data flow diagram.

## 2. Agent workflow — tool use / function calling

The agent is given five tools (Anthropic tool-use schema, see
`backend/app/agent/tools.py`):

| Tool | Purpose |
|---|---|
| `create_ticket` | File an IT support ticket (hardware/software/network/access) |
| `request_software` | Request install/upgrade/license for software |
| `schedule_meeting` | Schedule a meeting with a team (HR, IT, manager) |
| `check_ticket_status` | Look up an existing ticket by ID |
| `reset_password` | Trigger a password reset / account unlock |

When Claude decides an action is needed, it emits a `tool_use` block with
structured arguments. The backend's `mock_execute()` simulates the action and
returns a JSON object (`status`, `reference_id`, `timestamp`, echoed `input`,
`message`) — satisfying the challenge's definition of "execution" as valid
structured JSON output, without requiring a live production integration.

For informational queries, the same orchestrator retrieves relevant chunks
from the HCLTech Annual Report via FAISS and asks Claude to answer with inline
page citations, e.g. `(p. 45)`.

## 3. Design wireframe — employee dashboard

The dashboard (`frontend/index.html`) is a three-part layout:

- **Left sidebar:** available actions, knowledge base source, live backend
  status indicator.
- **Center chat log:** user/assistant message bubbles; assistant replies show
  page-citation tags inline; tool calls render as a separate action card
  showing the raw JSON result and a reference ID.
- **Bottom composer:** single-line input with example prompts shown on first
  load (one KB question, one ticket-filing example, one scheduling example).

## 4. Feasibility and business impact

- Retrieval is grounded in a real HCLTech artifact (the annual report), so
  the "Chat with PDF" test is answerable without any synthetic data.
- The IT Service Desk domain was chosen because ticket creation, software
  requests, and password resets are the highest-volume, most automatable
  categories of enterprise IT support — directly matching the "information
  overload" problem framed in the challenge brief.
- The two-path design (RAG vs. tool use) generalizes cleanly to HR Operations
  or Developer Support by swapping the ingested document and the tool
  definitions, without touching the orchestration logic.
