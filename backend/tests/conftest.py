"""Shared pytest setup. pytest loads this file BEFORE any test module.

Safety first: point every test at the TEST database, never the dev one. We overwrite the
variable (not setdefault), so an exported dev URL in your shell can't be used by accident.
"""

import os
from pathlib import Path

TEST_DATABASE_URL = os.environ.get(
    "HIRESENSE_TEST_DATABASE_URL",
    "postgresql+asyncpg://hiresense@localhost:5433/hiresense_test",
)
os.environ["HIRESENSE_DATABASE_URL"] = TEST_DATABASE_URL
os.environ["HIRESENSE_ENVIRONMENT"] = "test"
# Test-only signing key (not a real secret): tests must not depend on your local .env.
os.environ["HIRESENSE_JWT_SECRET"] = "test-only-jwt-secret-not-used-anywhere-else-0123456789"

import asyncio  # noqa: E402  (imports after the env setup on purpose)

import pytest  # noqa: E402
from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402

BACKEND_DIR = Path(__file__).resolve().parents[1]


def alembic_config() -> Config:
    return Config(str(BACKEND_DIR / "alembic.ini"))


@pytest.fixture(scope="session", autouse=True)
def migrated_test_database():
    """Once per test run: bring the test database schema up to date via the real migrations."""
    assert TEST_DATABASE_URL.endswith("_test"), "Refusing to run tests on a non-test database"
    command.upgrade(alembic_config(), "head")


@pytest.fixture
def anyio_backend():
    """Async tests (@pytest.mark.anyio) run on asyncio. anyio ships with FastAPI already."""
    return "asyncio"


async def _empty_tables() -> None:
    from sqlalchemy import text

    from app.db.session import engine

    async with engine.begin() as connection:  # begin() = transaction that commits at the end
        await connection.execute(text("TRUNCATE job_descriptions, users"))


@pytest.fixture
def clean_db():
    """For (sync) API tests that write data: start every test with empty tables."""
    asyncio.run(_empty_tables())
    yield
    asyncio.run(_empty_tables())
