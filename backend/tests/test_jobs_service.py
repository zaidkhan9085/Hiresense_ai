"""Service tests: no FastAPI, no HTTP. They call the service directly with a real DB session."""

from uuid import uuid4

import pytest
from sqlalchemy import delete

from app.db.session import SessionFactory
from app.modules.jobs.models import JobDescription
from app.modules.jobs.repository import SqlJobRepository
from app.modules.jobs.schemas import JobCreate, JobStatus, JobUpdate
from app.modules.jobs.service import InvalidJobError, JobNotFoundError, JobService

pytestmark = pytest.mark.anyio


@pytest.fixture
async def service():
    async with SessionFactory() as session:
        yield JobService(SqlJobRepository(session))
        await session.execute(delete(JobDescription))
        await session.commit()


async def test_create_then_get(service):
    job = await service.create(JobCreate(title="Backend Dev", description="APIs"))
    assert await service.get(job.id) == job


async def test_get_unknown_raises_domain_error_not_http(service):
    with pytest.raises(JobNotFoundError):
        await service.get(uuid4())


async def test_update_keeps_unsent_fields(service):
    job = await service.create(
        JobCreate(title="Backend Dev", description="APIs", location="Mumbai")
    )

    updated = await service.update(job.id, JobUpdate(status=JobStatus.OPEN))

    assert updated.status == JobStatus.OPEN
    assert updated.location == "Mumbai"  # not wiped, thanks to exclude_unset


async def test_update_that_breaks_rules_raises_and_leaves_row_unchanged(service):
    job = await service.create(JobCreate(title="Dev", description="x", min_experience_years=3))

    with pytest.raises(InvalidJobError) as caught:
        await service.update(job.id, JobUpdate(max_experience_years=1))

    assert "min_experience_years" in caught.value.details[0]["msg"]
    assert (await service.get(job.id)).max_experience_years is None  # nothing was saved
