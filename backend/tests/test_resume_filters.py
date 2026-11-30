import pytest
from factories import make_resume

from backend.resume_filters import filter_resumes, merge_skills, skill_counts

ASHA = make_resume(name="Asha", experience_years=4.5, skills=["Python", "FastAPI", "Docker"])
RAVI = make_resume(name="Ravi", experience_years=2, skills=["JavaScript", "React"])
MEERA = make_resume(name="Meera", experience_years=None, skills=["python", "Kafka"])
ALL = [ASHA, RAVI, MEERA]


def names(resumes):
    return [resume.name for resume in resumes]


def test_no_filters_returns_everyone():
    assert names(filter_resumes(ALL)) == ["Asha", "Ravi", "Meera"]


def test_min_experience_excludes_lower_and_unknown_experience():
    assert names(filter_resumes(ALL, min_experience=3)) == ["Asha"]


def test_required_skills_are_case_insensitive_and_all_required():
    assert names(filter_resumes(ALL, required_skills=["PYTHON"])) == ["Asha", "Meera"]
    assert names(filter_resumes(ALL, required_skills=["python", "docker"])) == ["Asha"]


def test_filters_combine():
    assert names(filter_resumes(ALL, min_experience=1, required_skills=["python"])) == ["Asha"]


def test_options_must_be_passed_by_name():
    with pytest.raises(TypeError):
        filter_resumes(ALL, 3)  # positional 3 is rejected because of the bare *


def test_skill_counts_most_common_first():
    assert skill_counts(ALL) == {
        "python": 2,
        "fastapi": 1,
        "docker": 1,
        "javascript": 1,
        "react": 1,
        "kafka": 1,
    }


def test_merge_skills_accepts_any_number_of_lists():
    assert merge_skills(["Python"], ["python", "Go"], ["Rust", " "]) == ["Python", "Go", "Rust"]
    assert merge_skills() == []


def test_make_resume_overrides_only_given_fields():
    resume = make_resume(name="Kabir")
    assert resume.name == "Kabir"
    assert resume.skills == ["Python"]  # default kept
