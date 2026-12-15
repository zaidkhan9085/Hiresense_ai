"""Turn extracted resume text into a structured, explainable candidate profile.

Pipeline position (Phase 4):
    extract_text (Step 1) -> clean_text -> split_sections -> parse_profile -> (Step 5) save

Pure functions: no database, no HTTP, no network. Rules-based (regex + heading synonyms), so
every field can be explained ("found in the EXPERIENCE section, line 3"). It does NOT read or
guess protected attributes (gender, age/DOB, religion, caste, marital status, photo).

Plain `def`: CPU work that the Celery worker will run (Step 4).
"""

import re
from dataclasses import dataclass, field
from datetime import date

from app.core.exceptions import AppError
from app.modules.resumes.extraction import normalize_text
from app.resume_parser import unique_case_insensitive  # reused from Phase 1

# --- section headings ---------------------------------------------------------------------

# Different resumes say the same thing differently. Map every known heading to one name.
HEADING_SYNONYMS: dict[str, set[str]] = {
    "summary": {"summary", "profile", "professional summary", "about me", "objective"},
    "skills": {"skills", "technical skills", "core competencies", "key skills", "tech stack"},
    "experience": {
        "experience",
        "work experience",
        "professional experience",
        "employment history",
        "work history",
    },
    "education": {"education", "academic background", "qualifications"},
    "projects": {"projects", "personal projects"},
    "certifications": {"certifications", "certificates"},
}
_HEADING_LOOKUP = {
    synonym: name for name, synonyms in HEADING_SYNONYMS.items() for synonym in synonyms
}

# --- regular expressions ------------------------------------------------------------------

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = re.compile(r"\+?\d[\d -]{8,14}\d")  # spaces/dashes only, never across lines
LOCATION_RE = re.compile(r"location\s*:\s*([^|\n]+)", re.IGNORECASE)
BULLET_RE = re.compile(r"^\s*[-•●▪*–]\s*")  # bullet symbols at the start of a line
# "Senior Engineer - Nimbus Payments (Jan 2022 - Present)"
JOB_LINE_RE = re.compile(r"^(?P<title>.+?)\s+[-|@]\s+(?P<company>.+?)\s*\((?P<period>[^()]+)\)$")
YEAR_RE = re.compile(r"\b(19|20)\d{2}\b")

MONTHS = {
    name: number
    for number, names in enumerate(
        [
            ("jan", "january"),
            ("feb", "february"),
            ("mar", "march"),
            ("apr", "april"),
            ("may",),
            ("jun", "june"),
            ("jul", "july"),
            ("aug", "august"),
            ("sep", "sept", "september"),
            ("oct", "october"),
            ("nov", "november"),
            ("dec", "december"),
        ],
        start=1,
    )
    for name in names
}
CURRENT_WORDS = {"present", "current", "now", "till date", "today"}


class ProfileParseError(AppError):
    status_code = 422
    code = "PROFILE_PARSE_FAILED"
    message = "Could not find the candidate's name in the resume"


# --- result types -------------------------------------------------------------------------


@dataclass
class WorkExperience:
    title: str
    company: str
    period_text: str  # exactly as written, for explanations: "Jan 2022 - Present"
    start: date | None = None
    end: date | None = None  # first day of the last month worked
    is_current: bool = False
    highlights: list[str] = field(default_factory=list)

    @property
    def months(self) -> int | None:
        if self.start is None or self.end is None:
            return None
        return _month_index(self.end) - _month_index(self.start) + 1  # both months included


@dataclass
class Education:
    text: str  # the full line, e.g. "B.Tech, Computer Science - Example Institute, 2019"
    year: int | None = None


@dataclass
class ParsedProfile:
    full_name: str
    email: str | None = None
    phone: str | None = None
    location: str | None = None
    summary: str | None = None
    current_title: str | None = None
    skills: list[str] = field(default_factory=list)
    experiences: list[WorkExperience] = field(default_factory=list)
    education: list[Education] = field(default_factory=list)
    total_experience_years: float | None = None  # ESTIMATE from job dates (see below)
    sections: dict[str, str] = field(default_factory=dict)  # raw text per section (Phase 5)
    warnings: list[str] = field(default_factory=list)  # what could not be parsed, and why


# --- step 1: cleaning ---------------------------------------------------------------------


def clean_text(text: str) -> str:
    """Deeper clean-up than normalize_text, but keep line breaks (they carry structure)."""
    text = normalize_text(text)
    text = re.sub(r"([a-z])-\n([a-z])", r"\1\2", text)  # "develop-\nment" -> "development"
    lines = []
    for line in text.split("\n"):
        if re.fullmatch(r"\s*page \d+( of \d+)?\s*", line, re.IGNORECASE):
            continue  # "Page 1 of 2" footers are noise
        line = BULLET_RE.sub("- ", line) if BULLET_RE.match(line) else line  # one bullet style
        lines.append(re.sub(r"[ \t]{2,}", " ", line).strip())  # collapse inner spaces
    return normalize_text("\n".join(lines))


# --- step 2: sections ---------------------------------------------------------------------


def heading_name(line: str) -> str | None:
    """'TECHNICAL SKILLS:' -> 'skills'. None if the line is not a known heading."""
    key = " ".join(line.strip().rstrip(":").lower().split())
    return _HEADING_LOOKUP.get(key)


def split_sections(text: str) -> tuple[list[str], dict[str, str]]:
    """Return (header lines before the first heading, {section name: section text})."""
    header: list[str] = []
    sections: dict[str, list[str]] = {}
    current: list[str] = header
    for line in text.split("\n"):
        name = heading_name(line)
        if name is not None:
            current = sections.setdefault(name, [])  # same heading twice -> same section
            continue
        current.append(line)
    cleaned = {name: "\n".join(lines).strip() for name, lines in sections.items()}
    return [line for line in header if line.strip()], cleaned


# --- step 3: fields -----------------------------------------------------------------------


def parse_profile(text: str, today: date | None = None) -> ParsedProfile:
    """Main entry point. `today` is a parameter so tests can fix "Present" to a known date."""
    today = today or date.today()
    header, sections = split_sections(clean_text(text))
    warnings: list[str] = []

    name = _find_name(header)
    if name is None:
        raise ProfileParseError()

    header_text = "\n".join(header)
    email = _first_match(EMAIL_RE, header_text) or _first_match(EMAIL_RE, text)
    phone = _first_match(PHONE_RE, header_text)
    location_match = LOCATION_RE.search(header_text)
    if email is None:
        warnings.append("No email address found")

    for required in ("skills", "experience", "education"):
        if required not in sections:
            warnings.append(f"No '{required}' section found")

    experiences = _parse_experiences(sections.get("experience", ""), today, warnings)
    current_jobs = [job for job in experiences if job.is_current]
    current_title = (current_jobs or experiences or [None])[0]

    return ParsedProfile(
        full_name=name,
        email=email.lower() if email else None,
        phone=" ".join(phone.split()) if phone else None,
        location=location_match.group(1).strip() if location_match else None,
        summary=sections.get("summary") or None,
        current_title=current_title.title if current_title else None,
        skills=_parse_skills(sections.get("skills", "")),
        experiences=experiences,
        education=_parse_education(sections.get("education", "")),
        total_experience_years=estimate_total_years(experiences),
        sections=sections,
        warnings=warnings,
    )


def _find_name(header: list[str]) -> str | None:
    """The name is the first short header line with no digits and no '@' or ':'."""
    for line in header:
        words = line.split()
        if 1 < len(words) <= 5 and not re.search(r"[\d@:|]", line):
            return line.strip()
    return None


def _first_match(pattern: re.Pattern[str], text: str) -> str | None:
    match = pattern.search(text)
    return match.group(0) if match else None


def _parse_skills(section: str) -> list[str]:
    # Skills come as "a, b, c", one per line, "a | b", or bullets.
    parts = re.split(r"[,|\n;]", section)
    candidates = [BULLET_RE.sub("", part) for part in parts]
    return [skill for skill in unique_case_insensitive(candidates) if len(skill) <= 50]


def _parse_experiences(section: str, today: date, warnings: list[str]) -> list[WorkExperience]:
    jobs: list[WorkExperience] = []
    for line in section.split("\n"):
        if not line.strip():
            continue
        match = JOB_LINE_RE.match(line)
        if match:
            job = WorkExperience(
                title=match["title"].strip(),
                company=match["company"].strip(),
                period_text=match["period"].strip(),
            )
            _apply_period(job, today, warnings)
            jobs.append(job)
        elif jobs:
            # Any other line belongs to the job above it. (DOCX bullets have no "- " marker.)
            jobs[-1].highlights.append(BULLET_RE.sub("", line).strip())
        else:
            warnings.append(f"Experience line not understood: {line[:60]!r}")
    return jobs


def _apply_period(job: WorkExperience, today: date, warnings: list[str]) -> None:
    """'Jan 2022 - Present' -> start=2022-01-01, end=<this month>, is_current=True."""
    parts = re.split(r"\s+(?:-|–|to)\s+", job.period_text, maxsplit=1, flags=re.IGNORECASE)
    if len(parts) != 2:
        warnings.append(f"Could not read dates {job.period_text!r} for {job.title}")
        return
    start_text, end_text = parts
    if end_text.strip().lower() in CURRENT_WORDS:
        job.is_current = True
        job.end = date(today.year, today.month, 1)
    else:
        job.end = parse_month_year(end_text, is_end=True)
    job.start = parse_month_year(start_text, is_end=False)
    if job.start is None or job.end is None or job.start > job.end:
        warnings.append(f"Could not read dates {job.period_text!r} for {job.title}")
        job.start = job.end = None


def parse_month_year(text: str, *, is_end: bool) -> date | None:
    """'Jul 2019' -> 2019-07-01. A year alone means January (start) or December (end)."""
    words = text.strip().lower().replace(",", " ").split()
    if len(words) == 2 and words[0] in MONTHS and words[1].isdigit():
        return date(int(words[1]), MONTHS[words[0]], 1)
    if len(words) == 1 and YEAR_RE.fullmatch(words[0]):
        return date(int(words[0]), 12 if is_end else 1, 1)
    return None


def _month_index(day: date) -> int:
    return day.year * 12 + day.month - 1  # months since year 0: easy subtraction


def estimate_total_years(experiences: list[WorkExperience]) -> float | None:
    """Add up the months worked, counting overlapping jobs only once.

    Example: 2018-2021 and 2021-Present overlap in 2021; merging the ranges first stops
    that year from being counted twice. An ESTIMATE for humans to check, never a decision.
    """
    ranges = sorted(
        (_month_index(job.start), _month_index(job.end))
        for job in experiences
        if job.start is not None and job.end is not None
    )
    if not ranges:
        return None

    merged: list[list[int]] = []
    for start, end in ranges:
        if merged and start <= merged[-1][1] + 1:  # overlaps or touches the previous range
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    total_months = sum(end - start + 1 for start, end in merged)
    return round(total_months / 12, 1)


def _parse_education(section: str) -> list[Education]:
    entries = []
    for line in section.split("\n"):
        if line.strip():
            years = [int(m.group(0)) for m in YEAR_RE.finditer(line)]
            entries.append(Education(text=line.strip(), year=max(years) if years else None))
    return entries
