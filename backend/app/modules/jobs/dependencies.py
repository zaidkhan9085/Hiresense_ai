"""Dependencies for the jobs module: functions FastAPI calls to build what an endpoint needs.

Chain:  endpoint -> get_job_service() -> get_job_repository()
Tests replace get_job_repository with app.dependency_overrides; nothing else changes.
"""

from typing import Annotated

from fastapi import Depends

from app.modules.jobs.repository import InMemoryJobRepository
from app.modules.jobs.service import JobService

# The in-memory store must be shared by all requests, so there is exactly one.
# (Phase 3: this becomes "open a database session per request".)
_repository = InMemoryJobRepository()


def get_job_repository() -> InMemoryJobRepository:
    return _repository


def get_job_service(
    repository: Annotated[InMemoryJobRepository, Depends(get_job_repository)],
) -> JobService:
    # A dependency can itself depend on another one; FastAPI resolves the chain.
    return JobService(repository)


# Reusable alias: an endpoint writes `service: JobServiceDep` instead of the long form.
JobServiceDep = Annotated[JobService, Depends(get_job_service)]
