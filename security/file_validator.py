from pathlib import Path
import fitz
from config.settings import MAX_UPLOAD_MB, MAX_PDF_PAGES

PDF_MAGIC = b"%PDF-"

class FileValidationError(ValueError):
    """Raised when an uploaded document fails validation."""

def validate_pdf_bytes(filename: str, content: bytes) -> None:
    if not filename or Path(filename).suffix.lower() != ".pdf":
        raise FileValidationError("Only files with a .pdf extension are accepted.")
    if not content:
        raise FileValidationError("The uploaded file is empty.")
    if len(content) > MAX_UPLOAD_MB * 1024 * 1024:
        raise FileValidationError(f"File exceeds the {MAX_UPLOAD_MB} MB upload limit.")
    if not content.startswith(PDF_MAGIC):
        raise FileValidationError("The file does not have a valid PDF signature.")
    try:
        with fitz.open(stream=content, filetype="pdf") as doc:
            if doc.is_encrypted:
                raise FileValidationError("Password-protected PDFs are not supported.")
            if doc.page_count < 1:
                raise FileValidationError("The PDF contains no pages.")
            if doc.page_count > MAX_PDF_PAGES:
                raise FileValidationError(f"PDF exceeds the {MAX_PDF_PAGES}-page limit.")
    except FileValidationError:
        raise
    except Exception as exc:
        raise FileValidationError("The PDF could not be opened or is damaged.") from exc
