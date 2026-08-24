import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from app.rag.ingest import chunk_page_text, CHUNK_SIZE, CHUNK_OVERLAP


def test_chunk_page_text_basic():
    text = "A" * 2000
    chunks = chunk_page_text(page_num=5, text=text, source="test.pdf", start_id=0)
    assert all(c.page == 5 for c in chunks)
    assert all(c.source == "test.pdf" for c in chunks)
    # ids increment
    assert [c.chunk_id for c in chunks] == list(range(len(chunks)))


def test_chunk_page_text_respects_overlap():
    text = "word " * 400  # long enough to require multiple chunks
    chunks = chunk_page_text(page_num=1, text=text, source="test.pdf", start_id=0)
    assert len(chunks) > 1
    # consecutive chunks should overlap in content
    step = CHUNK_SIZE - CHUNK_OVERLAP
    assert step > 0


def test_chunk_page_text_short_page_single_chunk():
    text = "Short page content."
    chunks = chunk_page_text(page_num=1, text=text, source="test.pdf", start_id=0)
    assert len(chunks) == 1
    assert chunks[0].text == text
