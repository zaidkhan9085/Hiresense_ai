"""Database tests: the migration, the table's rules, and models staying in sync with migrations."""

from decimal import Decimal

import pytest
from alembic import command
from conftest import alembic_config
from factories import insert_user
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError

from app.db.session import SessionFactory
from app.modules.jobs.models import JobDescription
from app.modules.jobs.schemas import JobStatus
from app.modules.users.models import User

pytestmark = pytest.mark.anyio  # every test in this file is async


@pytest.fixture
async def session():
    async with SessionFactory() as session:
        yield session
        await session.rollback()
        await session.execute(delete(JobDescription))  # leave the tables empty for the next test
        await session.execute(delete(User))
        await session.commit()


@pytest.fixture
async def owner(session):
    return await insert_user(session)  # every job needs a created_by user


def test_models_match_migrations():
    # Fails if someone changes models.py without writing a migration (like `alembic check`).
    command.check(alembic_config())


async def test_insert_uses_database_defaults(session, owner):
    job = JobDescription(
        title="Backend Developer", description="FastAPI + PostgreSQL", created_by=owner.id
    )
    session.add(job)  # like prisma.job.create(...), but saved only on commit
    await session.commit()

    saved = await session.scalar(select(JobDescription).where(JobDescription.id == job.id))

    assert saved is not None
    assert saved.status == JobStatus.DRAFT  # Python default
    assert saved.created_at is not None  # set by PostgreSQL (server_default=now())


async def test_check_constraint_rejects_min_above_max(session, owner):
    session.add(
        JobDescription(
            title="Dev",
            description="x",
            created_by=owner.id,
            min_experience_years=Decimal("5"),
            max_experience_years=Decimal("2"),
        )
    )
    with pytest.raises(IntegrityError, match="ck_job_descriptions_experience_range"):
        await session.commit()  # the DATABASE refuses it, even if the API check were skipped


async def test_job_without_existing_owner_is_rejected_by_foreign_key(session):
    import uuid

    session.add(JobDescription(title="Dev", description="x", created_by=uuid.uuid4()))
    with pytest.raises(IntegrityError, match="fk_job_descriptions_created_by_users"):
        await session.commit()


async def test_user_who_owns_jobs_cannot_be_deleted(session, owner):
    session.add(JobDescription(title="Dev", description="x", created_by=owner.id))
    await session.commit()

    await session.delete(owner)
    with pytest.raises(IntegrityError):  # ON DELETE RESTRICT: deactivate users instead
        await session.commit()
