from dataclasses import dataclass
from config.settings import CHUNK_SIZE, CHUNK_OVERLAP
from core.pdf_processor import PageText

@dataclass
class TextChunk:
    text: str
    document_name: str
    page_number: int
    chunk_id: str

def chunk_pages(pages: list[PageText], chunk_size: int = CHUNK_SIZE,
                overlap: int = CHUNK_OVERLAP) -> list[TextChunk]:
    if chunk_size < 100 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Require chunk_size >= 100 and 0 <= overlap < chunk_size.")
    result: list[TextChunk] = []
    for page in pages:
        # Prefer paragraph/sentence boundaries, but enforce a hard upper bound.
        text = " ".join(page.text.split())
        start = 0
        local_index = 0
        while start < len(text):
            end = min(start + chunk_size, len(text))
            if end < len(text):
                boundary = max(text.rfind(". ", start, end), text.rfind("; ", start, end), text.rfind(" ", start, end))
                if boundary > start + chunk_size // 2:
                    end = boundary + 1
            piece = text[start:end].strip()
            if piece:
                result.append(TextChunk(piece, page.document_name, page.page_number,
                                        f"{page.document_name}:p{page.page_number}:c{local_index}"))
                local_index += 1
            if end >= len(text):
                break
            start = max(end - overlap, start + 1)
    return result
