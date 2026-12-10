"""Service tests: no FastAPI, no HTTP. They call the service directly with a real DB session."""

from uuid import uuid4

import pytest
from factories import insert_user
from sqlalchemy import delete

from app.core.exceptions import ForbiddenError
from app.db.session import SessionFactory
from app.modules.jobs.models import JobDescription
from app.modules.jobs.repository import SqlJobRepository
from app.modules.jobs.schemas import JobCreate, JobStatus, JobUpdate
from app.modules.jobs.service import InvalidJobError, JobNotFoundError, JobService
from app.modules.users.models import User

pytestmark = pytest.mark.anyio


@pytest.fixture
async def session():
    async with SessionFactory() as session:
        yield session
        await session.rollback()
        await session.execute(delete(JobDescription))
        await session.execute(delete(User))
        await session.commit()


@pytest.fixture
async def service(session):
    return JobService(SqlJobRepository(session))


@pytest.fixture
async def recruiter(session):
    return await insert_user(session, "recruiter")


async def test_create_then_get(service, recruiter):
    job = await service.create(JobCreate(title="Backend Dev", description="APIs"), recruiter)
    assert await service.get(job.id) == job


async def test_get_unknown_raises_domain_error_not_http(service, recruiter):
    with pytest.raises(JobNotFoundError):
        await service.get(uuid4())


async def test_update_keeps_unsent_fields(service, recruiter):
    job = await service.create(
        JobCreate(title="Backend Dev", description="APIs", location="Mumbai"), recruiter
    )

    updated = await service.update(job.id, JobUpdate(status=JobStatus.OPEN), recruiter)

    assert updated.status == JobStatus.OPEN
    assert updated.location == "Mumbai"  # not wiped, thanks to exclude_unset


async def test_update_that_breaks_rules_raises_and_leaves_row_unchanged(service, recruiter):
    job = await service.create(
        JobCreate(title="Dev", description="x", min_experience_years=3), recruiter
    )

    with pytest.raises(InvalidJobError) as caught:
        await service.update(job.id, JobUpdate(max_experience_years=1), recruiter)

    assert "min_experience_years" in caught.value.details[0]["msg"]
    assert (await service.get(job.id)).max_experience_years is None  # nothing was saved


async def test_create_sets_owner_from_actor(service, recruiter):
    job = await service.create(JobCreate(title="Dev", description="x"), recruiter)
    assert job.created_by == recruiter.id


async def test_other_recruiter_cannot_update_or_delete(service, session, recruiter):
    job = await service.create(JobCreate(title="Dev", description="x"), recruiter)
    other = await insert_user(session, "recruiter")

    with pytest.raises(ForbiddenError):
        await service.update(job.id, JobUpdate(status=JobStatus.OPEN), other)
    with pytest.raises(ForbiddenError):
        await service.delete(job.id, other)


async def test_admin_can_update_and_delete_any_job(service, session, recruiter):
    job = await service.create(JobCreate(title="Dev", description="x"), recruiter)
    admin = await insert_user(session, "admin")

    updated = await service.update(job.id, JobUpdate(status=JobStatus.OPEN), admin)
    assert updated.status == JobStatus.OPEN
    await service.delete(job.id, admin)
    with pytest.raises(JobNotFoundError):
        await service.get(job.id)
