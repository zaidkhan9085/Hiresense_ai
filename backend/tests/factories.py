"""Test helpers that build objects with sensible defaults."""

from typing import Any

from backend.resume_parser import Resume


def make_resume(**overrides: Any) -> Resume:
    """Build a Resume; pass only the fields a test cares about.

    make_resume(name="Ravi", skills=["Go"])  -> defaults for everything else
    """
    fields: dict[str, Any] = {
        "name": "Test Candidate",
        "email": "test.candidate@example.com",
        "experience_years": 3.0,
        "skills": ["Python"],
    }
    fields.update(overrides)  # like JS {...defaults, ...overrides}
    return Resume(**fields)  # ** unpacks the dict into keyword arguments
