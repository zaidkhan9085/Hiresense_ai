"""Test helpers that build objects with sensible defaults."""

from typing import Any

from app.resume_parser import Resume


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


# --- users and auth (Phase 3 Step 4) ------------------------------------------------------

_password_hash_cache: list[str] = []  # Argon2 is slow on purpose: hash the test password once


def test_password_hash() -> str:
    from app.core.security import hash_password

    if not _password_hash_cache:
        _password_hash_cache.append(hash_password("S3cure-test-pass"))
    return _password_hash_cache[0]


async def insert_user(session, role: str = "recruiter", email: str | None = None):
    """Add + commit a synthetic user directly in the DB (no API call). Returns the User."""
    import uuid

    from app.modules.users.models import User
    from app.modules.users.schemas import UserRole

    user = User(
        email=email or f"{role}.{uuid.uuid4().hex[:8]}@example.com",
        hashed_password=test_password_hash(),
        full_name=f"Test {role.title()}",
        role=UserRole(role),
    )
    session.add(user)
    await session.commit()
    return user


def create_user_headers(role: str = "recruiter", email: str | None = None):
    """For sync API tests: create a user and return (user_id, Authorization headers)."""
    import asyncio

    from app.core.security import create_token
    from app.db.session import SessionFactory

    async def run():
        async with SessionFactory() as session:
            return (await insert_user(session, role, email)).id

    user_id = asyncio.run(run())
    return user_id, {"Authorization": f"Bearer {create_token(user_id, 'access')}"}
