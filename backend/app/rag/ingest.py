"""
RAG Ingestion Pipeline
-----------------------
Ingests the HCLTech Annual Integrated Report (PDF) into a FAISS vector store.
Every chunk retains its source page number so that answers can be cited
back to a specific page, as required by the "Chat with PDF" judging test.

Usage:
    python -m app.rag.ingest --pdf data/hcltech_annual_report_2024_25.pdf
"""
import argparse
import json
import os
import pickle
from dataclasses import dataclass, asdict
from pathlib import Path

import pymupdf as fitz  # PyMuPDF
import faiss
from sentence_transformers import SentenceTransformer

EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"  # ~80MB, CPU-friendly
CHUNK_SIZE = 800          # characters per chunk
CHUNK_OVERLAP = 150       # overlap to preserve context across chunk boundaries

INDEX_DIR = Path(__file__).resolve().parent.parent / "data" / "index"
INDEX_DIR.mkdir(parents=True, exist_ok=True)


@dataclass
class Chunk:
    chunk_id: int
    page: int
    text: str
    source: str


def extract_pages(pdf_path: str) -> list[tuple[int, str]]:
    """Extract text from every page of the PDF, keeping 1-indexed page numbers."""
    doc = fitz.open(pdf_path)
    pages = []
    for i, page in enumerate(doc, start=1):
        text = page.get_text("text").strip()
        if text:
            pages.append((i, text))
    doc.close()
    return pages


def chunk_page_text(page_num: int, text: str, source: str, start_id: int) -> list[Chunk]:
    """Split a single page's text into overlapping chunks, tagging each with its page."""
    chunks = []
    start = 0
    cid = start_id
    while start < len(text):
        end = start + CHUNK_SIZE
        piece = text[start:end].strip()
        if piece:
            chunks.append(Chunk(chunk_id=cid, page=page_num, text=piece, source=source))
            cid += 1
        start += CHUNK_SIZE - CHUNK_OVERLAP
    return chunks


def build_index(pdf_path: str, source_name: str | None = None) -> None:
    source_name = source_name or Path(pdf_path).name
    print(f"[ingest] Extracting text from {pdf_path} ...")
    pages = extract_pages(pdf_path)
    print(f"[ingest] Extracted {len(pages)} non-empty pages")

    all_chunks: list[Chunk] = []
    next_id = 0
    for page_num, text in pages:
        page_chunks = chunk_page_text(page_num, text, source_name, next_id)
        all_chunks.extend(page_chunks)
        next_id += len(page_chunks)

    print(f"[ingest] Created {len(all_chunks)} chunks (size={CHUNK_SIZE}, overlap={CHUNK_OVERLAP})")

    print(f"[ingest] Loading embedding model: {EMBEDDING_MODEL_NAME}")
    model = SentenceTransformer(EMBEDDING_MODEL_NAME)

    texts = [c.text for c in all_chunks]
    print("[ingest] Encoding chunks ...")
    embeddings = model.encode(texts, show_progress_bar=True, normalize_embeddings=True)

    dim = embeddings.shape[1]
    index = faiss.IndexFlatIP(dim)  # cosine sim via normalized inner product
    index.add(embeddings)

    faiss.write_index(index, str(INDEX_DIR / "faiss.index"))
    with open(INDEX_DIR / "chunks.pkl", "wb") as f:
        pickle.dump([asdict(c) for c in all_chunks], f)
    with open(INDEX_DIR / "meta.json", "w") as f:
        json.dump({
            "source": source_name,
            "num_pages": len(pages),
            "num_chunks": len(all_chunks),
            "embedding_model": EMBEDDING_MODEL_NAME,
            "chunk_size": CHUNK_SIZE,
            "chunk_overlap": CHUNK_OVERLAP,
        }, f, indent=2)

    print(f"[ingest] Done. Index + chunks saved to {INDEX_DIR}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ingest a PDF into the FAISS vector store")
    parser.add_argument("--pdf", required=True, help="Path to the HCLTech annual report PDF")
    parser.add_argument("--source-name", default=None, help="Display name for citations")
    args = parser.parse_args()
    build_index(args.pdf, args.source_name)
