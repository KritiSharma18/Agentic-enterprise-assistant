# Architecture

## Workflow

```mermaid
flowchart TD
    A[Employee query] --> B[Retrieve top 4 chunks<br/>FAISS + MiniLM]
    B --> C[Gemini<br/>system prompt + context + history + tool schemas]
    C -->|text| D[Answer with page citations]
    C -->|function call| E[Mock executor<br/>structured JSON]
    D --> F[UI: answer, pages, actions]
    E --> F
```

## Stack

| Layer | Choice | Why |
|---|---|---|
| LLM | Gemini (`gemini-3.6-flash`) | Supports function calling |
| Embeddings | `all-MiniLM-L6-v2` | Small and runs on CPU |
| Vector store | FAISS `IndexFlatIP` | Exact cosine similarity on normalized vectors |
| PDF parsing | PyMuPDF | Per-page text, so page numbers are kept |
| Backend | FastAPI | Typed API with automatic docs |
| UI | Streamlit, or a single HTML file | Easy to demo |

## Mixed query example

"What is the revenue growth, and file a ticket for my broken monitor?"

1. The top 4 chunks are retrieved.
2. A single Gemini call can return both answer text and a `create_ticket` call.
3. The mock executor returns JSON with a reference ID and timestamp.
4. The API returns `{answer, citations, actions}`. If the model returned no
   text, the action's message is used as the answer.

There is no second model call after the tool runs.
