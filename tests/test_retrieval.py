from core.text_chunker import chunk_pages
from core.pdf_processor import PageText

def test_chunking_preserves_source_metadata():
    page = PageText("paper.pdf", 3, "This is a scientific sentence. " * 100)
    chunks = chunk_pages([page], chunk_size=200, overlap=30)
    assert len(chunks) > 1
    assert all(c.document_name == "paper.pdf" and c.page_number == 3 for c in chunks)
    assert all(c.text for c in chunks)
