# Data folder

`index/` holds a pre-built index of the ITC Annual Report 2025:

- `faiss.index`: vector store
- `chunks.pkl`: chunk text and page numbers
- `meta.json`: ingestion details

## Rebuilding the index

Save the report PDF as `backend/app/data/itc_annual_report_2025.pdf`, then from
`backend/`:

```bash
python -m app.rag.ingest --pdf app/data/itc_annual_report_2025.pdf --source-name "ITC Annual Report 2025"
```
