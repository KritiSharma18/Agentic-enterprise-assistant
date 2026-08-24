# HCLTech Agentic Enterprise Assistant

A GenAI-powered "Agentic Enterprise Assistant" built for the **Kshitij 2026 NLP
Challenge**. It combines Retrieval-Augmented Generation over the HCLTech
Annual Integrated Report with function calling for mock IT Service Desk
actions (ticket filing, software requests, meeting scheduling, password
resets, ticket status checks).

## What it does

- **Answers questions** about the HCLTech Annual Report, citing the page
  number each fact came from.
- **Takes action** on employee requests — "file a ticket for my broken VPN",
  "schedule a meeting with HR" — by calling structured tools and returning
  valid JSON, no live backend integration required.
- **Handles mixed requests** in one turn (an informational question plus an
  action) via a single Claude-driven orchestrator.

## Project structure

```
hcltech-agentic-assistant/
├── backend/
│   ├── app/
│   │   ├── rag/            # PDF ingestion + FAISS retriever
│   │   ├── agent/          # tool schemas + orchestrator (RAG + function calling)
│   │   ├── api/            # FastAPI routes
│   │   ├── core/           # config
│   │   └── data/           # place the HCLTech PDF + generated index here
│   ├── requirements.txt
│   └── app/main.py
├── frontend/
│   └── index.html          # single-file chat dashboard
├── docs/
│   ├── architecture.md      # data flow + tech choices
│   └── preliminary-submission.md
├── tests/
│   ├── test_tools.py
│   └── test_ingest.py
└── README.md
```

## Setup

### 1. Install backend dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Get the mandatory dataset

Download the HCLTech Annual Integrated Report (2024-25) from
[HCLTech Investor Relations](https://www.hcltech.com/corporate/hcltech-annual-report-2024-25)
and save it as `backend/app/data/hcltech_annual_report_2024_25.pdf`.
See `backend/app/data/README.md` for details.

### 3. Build the vector index

```bash
cd backend
python -m app.rag.ingest --pdf app/data/hcltech_annual_report_2024_25.pdf
```

### 4. Set your Anthropic API key

```bash
export ANTHROPIC_API_KEY=sk-ant-...
```

### 5. Run the backend

```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

### 6. Open the frontend

Open `frontend/index.html` directly in a browser (it talks to
`http://localhost:8000/api` by default). For a quick local server:

```bash
cd frontend
python -m http.server 5500
```

## Running tests

```bash
pip install pytest
python -m pytest tests/ -v
```

All 8 tests cover tool-schema validity, mock action execution, and the PDF
chunking logic (no API key or network access required).

## Example queries

- "What is HCLTech's revenue growth this year?" → RAG answer with page citation
- "My laptop won't connect to the VPN, please file a ticket" → `create_ticket` action
- "Schedule a meeting with HR to discuss my leave policy" → `schedule_meeting` action
- "What are the key risks mentioned on page 45?" → RAG answer, direct page lookup

## Notes

- `Execution` for actions means generating a valid structured JSON payload
  (per the challenge's problem statement) — no live production server is
  called.
- The embedding model (`all-MiniLM-L6-v2`) was deliberately chosen to be
  small and CPU-only so the project runs on a standard laptop.

## License

Built for the Kshitij 2026 NLP Challenge (Language Wizards) at IIT Kharagpur.
