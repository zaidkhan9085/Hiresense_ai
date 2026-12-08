"""Database tests: the migration, the table's rules, and models staying in sync with migrations."""

from decimal import Decimal

import pytest
from alembic import command
from conftest import alembic_config
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError

from app.db.session import SessionFactory
from app.modules.jobs.models import JobDescription
from app.modules.jobs.schemas import JobStatus

pytestmark = pytest.mark.anyio  # every test in this file is async


@pytest.fixture
async def session():
    async with SessionFactory() as session:
        yield session
        await session.rollback()
        await session.execute(delete(JobDescription))  # leave the table empty for the next test
        await session.commit()


def test_models_match_migrations():
    # Fails if someone changes models.py without writing a migration (like `alembic check`).
    command.check(alembic_config())


async def test_insert_uses_database_defaults(session):
    job = JobDescription(title="Backend Developer", description="FastAPI + PostgreSQL")
    session.add(job)  # like prisma.job.create(...), but saved only on commit
    await session.commit()

    saved = await session.scalar(select(JobDescription).where(JobDescription.id == job.id))

    assert saved is not None
    assert saved.status == JobStatus.DRAFT  # Python default
    assert saved.created_at is not None  # set by PostgreSQL (server_default=now())


async def test_check_constraint_rejects_min_above_max(session):
    session.add(
        JobDescription(
            title="Dev",
            description="x",
            min_experience_years=Decimal("5"),
            max_experience_years=Decimal("2"),
        )
    )
    with pytest.raises(IntegrityError, match="ck_job_descriptions_experience_range"):
        await session.commit()  # the DATABASE refuses it, even if the API check were skipped
