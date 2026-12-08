"""Service tests: no FastAPI, no HTTP. This works because the service never imports FastAPI."""

from uuid import uuid4

import pytest

from app.modules.jobs.repository import InMemoryJobRepository
from app.modules.jobs.schemas import JobCreate, JobStatus, JobUpdate
from app.modules.jobs.service import InvalidJobError, JobNotFoundError, JobService


@pytest.fixture
def service() -> JobService:
    return JobService(InMemoryJobRepository())


def test_create_then_get(service):
    job = service.create(JobCreate(title="Backend Dev", description="APIs"))
    assert service.get(job.id) == job


def test_get_unknown_raises_domain_error_not_http(service):
    with pytest.raises(JobNotFoundError):
        service.get(uuid4())


def test_update_keeps_unsent_fields(service):
    job = service.create(JobCreate(title="Backend Dev", description="APIs", location="Mumbai"))

    updated = service.update(job.id, JobUpdate(status=JobStatus.OPEN))

    assert updated.status == JobStatus.OPEN
    assert updated.location == "Mumbai"  # not wiped, thanks to exclude_unset


def test_update_that_breaks_rules_raises_invalid_job_error(service):
    job = service.create(JobCreate(title="Dev", description="x", min_experience_years=3))

    with pytest.raises(InvalidJobError) as caught:
        service.update(job.id, JobUpdate(max_experience_years=1))

    assert "min_experience_years" in caught.value.details[0]["msg"]
