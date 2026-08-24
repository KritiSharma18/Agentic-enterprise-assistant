# Data folder

This folder holds the mandatory dataset for the challenge and the generated
FAISS index (created after ingestion, ignored by git).

## 1. Download the mandatory PDF

Go to the HCLTech Investor Relations page and download the latest Annual
Integrated Report (2024-25):

https://www.hcltech.com/corporate/hcltech-annual-report-2024-25

Save it here as:

```
backend/app/data/hcltech_annual_report_2024_25.pdf
```

## 2. Build the vector index

From `backend/`:

```bash
pip install -r requirements.txt
python -m app.rag.ingest --pdf app/data/hcltech_annual_report_2024_25.pdf
```

This creates `app/data/index/` containing:
- `faiss.index` — the vector store
- `chunks.pkl` — chunk text + page numbers, used for citations
- `meta.json` — ingestion metadata (page count, chunk count, embedding model)

## 3. Run the server

```bash
export ANTHROPIC_API_KEY=sk-ant-...
uvicorn app.main:app --reload --port 8000
```
