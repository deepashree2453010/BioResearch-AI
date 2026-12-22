from dataclasses import dataclass
import fitz
from security.file_validator import validate_pdf_bytes

@dataclass
class PageText:
    document_name: str
    page_number: int
    text: str

def extract_pdf_text(filename: str, content: bytes) -> list[PageText]:
    validate_pdf_bytes(filename, content)
    pages: list[PageText] = []
    with fitz.open(stream=content, filetype="pdf") as doc:
        for index, page in enumerate(doc):
            text = page.get_text("text", sort=True).strip()
            if text:
                pages.append(PageText(filename, index + 1, text))
    if not pages:
        raise ValueError("No selectable text was found. This may be a scanned PDF; OCR is not included in this version.")
    return pages
