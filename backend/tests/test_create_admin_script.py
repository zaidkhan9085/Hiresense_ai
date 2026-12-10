"""Tests for scripts/create_admin.py (the function, not the interactive prompts)."""

import pytest
from factories import insert_user
from pydantic import ValidationError
from sqlalchemy import delete

from app.db.session import SessionFactory
from app.modules.users.models import User
from app.modules.users.schemas import UserRole
from scripts.create_admin import create_or_promote_admin

pytestmark = pytest.mark.anyio


@pytest.fixture
async def session():
    async with SessionFactory() as session:
        yield session
        await session.rollback()
        await session.execute(delete(User))
        await session.commit()


async def test_creates_a_new_admin(session):
    user, created = await create_or_promote_admin(
        session, "First.Admin@example.com", "First Admin", "S3cure-test-pass"
    )
    assert created is True
    assert user.role == UserRole.ADMIN
    assert user.email == "first.admin@example.com"
    assert user.hashed_password.startswith("$argon2")


async def test_promotes_and_reactivates_an_existing_user(session):
    existing = await insert_user(session, "viewer", email="old.user@example.com")
    existing.is_active = False
    await session.commit()
    old_hash = existing.hashed_password

    user, created = await create_or_promote_admin(
        session, "old.user@example.com", "Old User", "ignored-password"
    )
    assert created is False
    assert user.id == existing.id
    assert user.role == UserRole.ADMIN and user.is_active
    assert user.hashed_password == old_hash  # existing password is kept


async def test_rejects_a_weak_password(session):
    with pytest.raises(ValidationError):
        await create_or_promote_admin(session, "a@example.com", "A", "short")
