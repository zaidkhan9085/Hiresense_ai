"""Get plain text out of resume files: PDF (PyMuPDF) and DOCX (python-docx).

Plain `def` on purpose: both libraries are synchronous and CPU-heavy. Later the Celery
worker (Phase 4 Step 4) calls these, so the API's event loop is never blocked.

Only text is extracted. Scanned PDFs (images of text) have no text layer -> NoTextFoundError.
OCR is out of scope for now.
"""

import re
import unicodedata
import zipfile
from pathlib import Path

import docx
import pymupdf
from docx.opc.exceptions import PackageNotFoundError
from docx.table import Table

from app.core.exceptions import AppError

SUPPORTED_EXTENSIONS = {".pdf", ".docx"}
MAX_PDF_PAGES = 20  # a resume is 1-3 pages; refusing huge files protects the worker


class ExtractionError(AppError):
    status_code = 422
    code = "EXTRACTION_FAILED"
    message = "Could not read text from this file"


class UnsupportedFileTypeError(ExtractionError):
    status_code = 415  # Unsupported Media Type
    code = "UNSUPPORTED_FILE_TYPE"
    message = "Only PDF and DOCX files are supported"


class NoTextFoundError(ExtractionError):
    code = "NO_TEXT_FOUND"
    message = "No text found (is it a scanned image? OCR is not supported)"


def extract_text(path: Path) -> str:
    """Pick the extractor by file extension, then normalise the text."""
    extension = path.suffix.lower()
    if extension == ".pdf":
        raw = _extract_pdf(path)
    elif extension == ".docx":
        raw = _extract_docx(path)
    else:
        raise UnsupportedFileTypeError(details={"extension": extension or None})

    text = normalize_text(raw)
    if not text:
        raise NoTextFoundError()
    return text


def _extract_pdf(path: Path) -> str:
    try:
        # `with` closes the file even if an error happens (like try/finally in JS)
        with pymupdf.open(path, filetype="pdf") as document:
            if document.needs_pass:
                raise ExtractionError("PDF is password-protected")
            if document.page_count > MAX_PDF_PAGES:
                raise ExtractionError(
                    f"PDF has too many pages (max {MAX_PDF_PAGES})",
                    details={"pages": document.page_count},
                )
            # sort=True: read top-to-bottom, left-to-right, even if the PDF stores it differently
            return "\n".join(page.get_text("text", sort=True) for page in document)
    except ExtractionError:
        raise
    except (pymupdf.FileDataError, RuntimeError, ValueError) as error:  # damaged / not a PDF
        raise ExtractionError("File is not a valid PDF") from error


def _extract_docx(path: Path) -> str:
    try:
        document = docx.Document(str(path))
    except (PackageNotFoundError, zipfile.BadZipFile, KeyError, ValueError) as error:
        raise ExtractionError("File is not a valid DOCX") from error

    lines: list[str] = []
    # iter_inner_content(): paragraphs AND tables in their real order in the document
    for block in document.iter_inner_content():
        if isinstance(block, Table):
            for row in block.rows:
                cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                lines.append(", ".join(cells))
        else:
            lines.append(block.text)
    return "\n".join(lines)


def normalize_text(text: str) -> str:
    """Small, safe clean-up shared by all formats (deeper cleaning is Step 2)."""
    text = unicodedata.normalize("NFKC", text)  # "ﬁ" ligature -> "fi", full-width -> normal
    text = text.replace("\x00", "").replace("\r\n", "\n").replace("\r", "\n")
    lines = [line.rstrip() for line in text.split("\n")]
    text = "\n".join(lines)
    text = re.sub(r"\n{3,}", "\n\n", text)  # at most one empty line in a row
    return text.strip()
