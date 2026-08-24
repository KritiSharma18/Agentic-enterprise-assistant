"""
RAG Retriever
-------------
Loads the FAISS index built by ingest.py and retrieves the top-k most
relevant chunks (with page numbers) for a given query.
"""
import pickle
from pathlib import Path

import faiss
from sentence_transformers import SentenceTransformer

from app.rag.ingest import EMBEDDING_MODEL_NAME, INDEX_DIR


class Retriever:
    def __init__(self, index_dir: Path = INDEX_DIR):
        index_path = index_dir / "faiss.index"
        chunks_path = index_dir / "chunks.pkl"

        if not index_path.exists() or not chunks_path.exists():
            raise FileNotFoundError(
                f"No index found at {index_dir}. Run: "
                f"python -m app.rag.ingest --pdf <path_to_pdf>"
            )

        self.index = faiss.read_index(str(index_path))
        with open(chunks_path, "rb") as f:
            self.chunks = pickle.load(f)

        self.model = SentenceTransformer(EMBEDDING_MODEL_NAME)

    def retrieve(self, query: str, top_k: int = 4) -> list[dict]:
        query_vec = self.model.encode([query], normalize_embeddings=True)
        scores, indices = self.index.search(query_vec, top_k)

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx == -1:
                continue
            chunk = self.chunks[idx]
            results.append({
                "text": chunk["text"],
                "page": chunk["page"],
                "source": chunk["source"],
                "score": float(score),
            })
        return results

    def format_context(self, results: list[dict]) -> str:
        """Format retrieved chunks into a context block with page tags for citation."""
        blocks = []
        for r in results:
            blocks.append(f"[Page {r['page']} | {r['source']}]\n{r['text']}")
        return "\n\n---\n\n".join(blocks)


# Singleton, lazily initialized so the app can boot even before ingestion
_retriever_instance: Retriever | None = None


def get_retriever() -> Retriever:
    global _retriever_instance
    if _retriever_instance is None:
        _retriever_instance = Retriever()
    return _retriever_instance
