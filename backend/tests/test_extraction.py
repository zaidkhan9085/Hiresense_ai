"""Tests for PDF/DOCX text extraction and the synthetic dataset. No database needed."""

from pathlib import Path

import docx
import pymupdf
import pytest

from app.modules.resumes.extraction import (
    MAX_PDF_PAGES,
    ExtractionError,
    NoTextFoundError,
    UnsupportedFileTypeError,
    extract_text,
    normalize_text,
)
from scripts.generate_synthetic_resumes import (
    OUTPUT_DIR,
    RESUMES,
    SyntheticResume,
    write_docx,
    write_pdf,
)

RESUMES_BY_STEM = {resume.file_stem: resume for resume in RESUMES}


def resume_file(resume: SyntheticResume, tmp_path: Path, file_type: str) -> Path:
    """Write `resume` as a fresh PDF or DOCX in pytest's temporary folder."""
    path = tmp_path / f"{resume.file_stem}.{file_type}"
    (write_pdf if file_type == "pdf" else write_docx)(resume, path)
    return path


# --- the committed dataset ----------------------------------------------------------------


def test_dataset_has_four_pdfs_and_four_docx_files():
    files = sorted(OUTPUT_DIR.glob("*.pdf")) + sorted(OUTPUT_DIR.glob("*.docx"))
    assert len(files) == 8
    assert {path.stem for path in files} == set(RESUMES_BY_STEM)


@pytest.mark.parametrize("resume", RESUMES, ids=lambda r: f"{r.file_stem}.{r.file_type}")
def test_every_dataset_file_extracts_its_key_facts(resume):
    text = extract_text(OUTPUT_DIR / f"{resume.file_stem}.{resume.file_type}")

    assert text.splitlines()[0] == resume.name  # the name comes first
    assert resume.email in text
    for skill in resume.skills:
        assert skill in text
    for job in resume.jobs:
        assert job.company in text
    assert resume.heading("experience").upper() in text


def test_dataset_uses_only_synthetic_emails():
    for resume in RESUMES:
        assert resume.email.endswith("@example.com")


# --- PDF ----------------------------------------------------------------------------------


def test_multi_page_pdf_keeps_text_from_every_page():
    path = OUTPUT_DIR / "kavya_reddy.pdf"
    with pymupdf.open(path) as document:
        assert document.page_count == 2

    text = extract_text(path)
    assert "Lakeside Analytics" in text  # page 1
    assert "Demo Corp" in text  # page 2
    assert text.rstrip().endswith("B.Sc, Mathematics - Demo College, 2015")


def test_pdf_without_text_raises_no_text_found(tmp_path):
    # A blank page has no text layer, just like a scanned image.
    path = tmp_path / "scanned.pdf"
    with pymupdf.open() as document:
        document.new_page()
        document.save(path)

    with pytest.raises(NoTextFoundError):
        extract_text(path)


def test_pdf_with_too_many_pages_is_refused(tmp_path):
    path = tmp_path / "huge.pdf"
    with pymupdf.open() as document:
        for _ in range(MAX_PDF_PAGES + 1):
            document.new_page().insert_text((72, 72), "page")
        document.save(path)

    with pytest.raises(ExtractionError, match="too many pages"):
        extract_text(path)


def test_password_protected_pdf_is_refused(tmp_path):
    path = tmp_path / "locked.pdf"
    with pymupdf.open() as document:
        document.new_page().insert_text((72, 72), "secret")
        document.save(path, encryption=pymupdf.PDF_ENCRYPT_AES_256, user_pw="pw", owner_pw="owner")

    with pytest.raises(ExtractionError, match="password"):
        extract_text(path)


@pytest.mark.parametrize("suffix", [".pdf", ".docx"])
def test_damaged_file_raises_extraction_error(tmp_path, suffix):
    path = tmp_path / f"broken{suffix}"
    path.write_bytes(b"this is not really a document")

    with pytest.raises(ExtractionError) as caught:
        extract_text(path)
    assert caught.value.code == "EXTRACTION_FAILED"


# --- DOCX ---------------------------------------------------------------------------------


def test_docx_table_cells_are_extracted_in_order(tmp_path):
    resume = RESUMES_BY_STEM["sneha_kulkarni"]
    assert resume.skills_as_table

    text = extract_text(resume_file(resume, tmp_path, "docx"))
    lines = text.splitlines()

    skills_at = lines.index("SKILLS")
    assert lines[skills_at + 1] == "Python, Django, FastAPI"  # table row 1
    assert lines[skills_at + 2] == "Celery, PostgreSQL, Docker"  # table row 2
    assert lines[skills_at + 3] == "EXPERIENCE"  # table stayed in its place


def test_empty_docx_raises_no_text_found(tmp_path):
    path = tmp_path / "empty.docx"
    docx.Document().save(str(path))

    with pytest.raises(NoTextFoundError):
        extract_text(path)


# --- shared rules -------------------------------------------------------------------------


@pytest.mark.parametrize("name", ["resume.txt", "resume.doc", "resume"])
def test_unsupported_extension_is_refused(tmp_path, name):
    path = tmp_path / name
    path.write_text("Name: Test")

    with pytest.raises(UnsupportedFileTypeError) as caught:
        extract_text(path)
    assert caught.value.status_code == 415


def test_extension_check_ignores_case(tmp_path):
    resume = RESUMES_BY_STEM["rohan_das"]
    path = resume_file(resume, tmp_path, "pdf").rename(tmp_path / "ROHAN.PDF")
    assert extract_text(path).startswith("Rohan Das")


def test_same_resume_gives_same_facts_from_pdf_and_docx(tmp_path):
    resume = RESUMES_BY_STEM["priya_sharma"]
    from_pdf = extract_text(resume_file(resume, tmp_path, "pdf"))
    from_docx = extract_text(resume_file(resume, tmp_path, "docx"))

    for fact in [resume.name, resume.email, "FastAPI", "Nimbus Payments"]:
        assert fact in from_pdf and fact in from_docx


def test_normalize_text():
    raw = "  Name: Asha\r\n\r\n\r\n\r\nSkills: ﬁntech\x00, Python   \n"
    assert normalize_text(raw) == "Name: Asha\n\nSkills: fintech, Python"
