"""Filter candidates and count skills (Phase 1: functions in depth, comprehensions).

Plain-Python versions of things recruiters will do later through the API and the database.
"""

from collections import Counter
from collections.abc import Iterable

from backend.resume_parser import Resume, unique_case_insensitive


def filter_resumes(
    resumes: Iterable[Resume],
    *,  # everything after this must be passed by name: min_experience=3, not just 3
    min_experience: float | None = None,
    required_skills: Iterable[str] = (),
) -> list[Resume]:
    """Keep resumes with at least `min_experience` years AND all `required_skills` (any case)."""
    required = {skill.lower() for skill in required_skills}  # set comprehension
    return [  # list comprehension: [expression for item in items if condition]
        resume
        for resume in resumes
        if _has_experience(resume, min_experience)
        and required.issubset(skill.lower() for skill in resume.skills)
    ]


def _has_experience(resume: Resume, minimum: float | None) -> bool:
    if minimum is None:  # no filter requested
        return True
    return resume.experience_years is not None and resume.experience_years >= minimum


def skill_counts(resumes: Iterable[Resume]) -> dict[str, int]:
    """How many resumes mention each skill (lower-case), most common first."""
    counter = Counter(skill.lower() for resume in resumes for skill in resume.skills)
    return dict(counter.most_common())


def merge_skills(*skill_lists: Iterable[str]) -> list[str]:
    """Combine any number of skill lists into one, without duplicates.

    merge_skills(["Python"], ["python", "Go"], ["Rust"]) -> ["Python", "Go", "Rust"]
    """
    return unique_case_insensitive(skill for skills in skill_lists for skill in skills)
