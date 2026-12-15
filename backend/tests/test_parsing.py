"""Tests for resume text -> ParsedProfile. Pure functions: no database, no network."""

from datetime import date

import pytest

from app.modules.resumes.extraction import extract_text
from app.modules.resumes.parsing import (
    ProfileParseError,
    clean_text,
    estimate_total_years,
    heading_name,
    parse_month_year,
    parse_profile,
    split_sections,
)
from scripts.generate_synthetic_resumes import OUTPUT_DIR, RESUMES

TODAY = date(2026, 12, 15)  # fixed, so "Present" always means Dec 2026 in these tests


def parse_dataset_file(resume):
    return parse_profile(
        extract_text(OUTPUT_DIR / f"{resume.file_stem}.{resume.file_type}"), today=TODAY
    )


# --- the whole dataset (PDF and DOCX) -----------------------------------------------------


@pytest.mark.parametrize("resume", RESUMES, ids=lambda r: f"{r.file_stem}.{r.file_type}")
def test_every_dataset_resume_parses_to_its_source_data(resume):
    profile = parse_dataset_file(resume)

    assert profile.full_name == resume.name
    assert profile.email == resume.email
    assert profile.phone == resume.phone
    assert profile.location == resume.location
    assert profile.summary == resume.summary
    assert profile.skills == resume.skills  # same items, same order, nothing extra
    assert [(j.title, j.company) for j in profile.experiences] == [
        (j.title, j.company) for j in resume.jobs
    ]
    assert [j.highlights for j in profile.experiences] == [j.bullets for j in resume.jobs]
    assert [e.text for e in profile.education] == resume.education
    assert profile.warnings == []


@pytest.mark.parametrize(
    ("stem", "years"),
    [
        ("priya_sharma", 7.5),  # Jan 2022-Dec 2026 (60 months) + Jul 2019-Dec 2021 (30)
        ("vikram_singh", 9.0),  # 2018-2021 and 2021-Present overlap in 2021: counted once
        ("kavya_reddy", 10.0),  # four back-to-back jobs, 2017 to 2026
        ("rohan_das", 0.5),  # Jan-Jun 2026 internship = 6 months
    ],
)
def test_total_experience_is_estimated_from_job_dates(stem, years):
    resume = next(r for r in RESUMES if r.file_stem == stem)
    assert parse_dataset_file(resume).total_experience_years == years


def test_current_title_comes_from_the_current_job():
    profile = parse_dataset_file(RESUMES[0])  # Priya
    assert profile.current_title == "Senior Backend Engineer"
    assert profile.experiences[0].is_current
    assert not profile.experiences[1].is_current


# --- headings and sections ----------------------------------------------------------------


@pytest.mark.parametrize(
    ("line", "expected"),
    [
        ("SKILLS", "skills"),
        ("Technical Skills:", "skills"),
        ("  core   competencies ", "skills"),
        ("Employment History", "experience"),
        ("PROFILE", "summary"),
        ("Python, FastAPI", None),
        ("Skills: Python", None),  # a line with content is not a heading
    ],
)
def test_heading_name(line, expected):
    assert heading_name(line) == expected


def test_split_sections_keeps_header_and_merges_repeated_headings():
    lines = ["Asha Test", "Email: a@example.com", "SKILLS", "Python", "EXPERIENCE"]
    text = "\n".join([*lines, "Dev - X (2020 - 2021)", "Skills", "Go"])
    header, sections = split_sections(text)

    assert header == ["Asha Test", "Email: a@example.com"]
    assert sections["skills"] == "Python\nGo"
    assert sections["experience"] == "Dev - X (2020 - 2021)"


# --- cleaning -----------------------------------------------------------------------------


def test_clean_text_fixes_hyphenation_bullets_footers_and_spaces():
    raw = "Built  data   pipe-\nlines\n• Used Python\n▪ Used SQL\nPage 2 of 3\n"
    assert clean_text(raw) == "Built data pipelines\n- Used Python\n- Used SQL"


def test_clean_text_keeps_date_ranges_and_tech_names():
    raw = "Dev - X (2019-\n2021)\nC#, .NET, Node.js"
    assert "2019-\n2021" in clean_text(raw)  # digits are not "hyphenated words"
    assert "C#, .NET, Node.js" in clean_text(raw)


# --- dates --------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("text", "is_end", "expected"),
    [
        ("Jul 2019", False, date(2019, 7, 1)),
        ("September 2020", True, date(2020, 9, 1)),
        ("Sept, 2020", False, date(2020, 9, 1)),
        ("2018", False, date(2018, 1, 1)),  # year only: start of the year
        ("2018", True, date(2018, 12, 1)),  # year only: end of the year
        ("Summer 2018", False, None),
        ("soon", True, None),
    ],
)
def test_parse_month_year(text, is_end, expected):
    assert parse_month_year(text, is_end=is_end) == expected


def test_unreadable_dates_give_a_warning_not_a_crash():
    job_line = "Dev - Example Co (sometime - later)"
    text = f"Asha Test\nEXPERIENCE\n{job_line}\nSKILLS\nPython\nEDUCATION\nB.Sc"
    profile = parse_profile(text, today=TODAY)

    assert profile.experiences[0].start is None
    assert profile.total_experience_years is None
    assert any("Could not read dates" in w for w in profile.warnings)


def test_end_before_start_is_rejected_with_a_warning():
    text = "Asha Test\nEXPERIENCE\nDev - Example Co (2022 - 2019)\nSKILLS\nGo\nEDUCATION\nB.Sc"
    profile = parse_profile(text, today=TODAY)
    assert profile.experiences[0].months is None
    assert profile.warnings


def test_estimate_total_years_without_dates_is_none():
    assert estimate_total_years([]) is None


# --- robustness and privacy ---------------------------------------------------------------


def test_missing_sections_and_email_are_reported_as_warnings():
    profile = parse_profile("Asha Test\nSKILLS\nPython", today=TODAY)

    assert profile.skills == ["Python"]
    assert "No email address found" in profile.warnings
    assert "No 'experience' section found" in profile.warnings
    assert "No 'education' section found" in profile.warnings


def test_resume_without_a_name_raises():
    with pytest.raises(ProfileParseError):
        parse_profile("Email: a@example.com\nSKILLS\nPython", today=TODAY)


def test_skills_in_bullets_or_pipes_are_split_and_deduplicated():
    text = "Asha Test\nSKILLS\n- Python | FastAPI\n• python\n- Docker; SQL"
    assert parse_profile(text, today=TODAY).skills == ["Python", "FastAPI", "Docker", "SQL"]


def test_protected_attributes_are_never_extracted():
    # Synthetic resume that (wrongly) includes personal details. The parser must ignore them.
    text = (
        "Asha Test\n"
        "Email: asha.test@example.com | Phone: +91 90000 00099\n"
        "Date of Birth: 01/01/1995 | Gender: Female | Marital Status: Single\n"
        "SKILLS\nPython"
    )
    profile = parse_profile(text, today=TODAY)

    stored = str(vars(profile)).lower()
    for word in ("gender", "female", "marital", "single", "1995", "birth"):
        assert word not in stored  # header lines (where these were) are not stored
    assert profile.phone == "+91 90000 00099"
