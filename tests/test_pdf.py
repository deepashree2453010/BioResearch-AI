import fitz
import pytest
from core.pdf_processor import extract_pdf_text
from security.file_validator import validate_pdf_bytes, FileValidationError

def make_pdf(text="Research paper sample"):
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), text)
    data = doc.tobytes()
    doc.close()
    return data

def test_extract_pdf_text_keeps_page_number():
    pages = extract_pdf_text("sample.pdf", make_pdf())
    assert len(pages) == 1
    assert pages[0].page_number == 1
    assert "Research paper" in pages[0].text

def test_reject_non_pdf_extension():
    with pytest.raises(FileValidationError):
        validate_pdf_bytes("paper.txt", b"%PDF-fake")

def test_reject_wrong_signature():
    with pytest.raises(FileValidationError):
        validate_pdf_bytes("paper.pdf", b"not a pdf")
