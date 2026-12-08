"""Business logic for job descriptions. No FastAPI imports: it raises AppError subclasses,
and the handlers in app/core/errors.py turn them into HTTP responses.
(Later, Celery workers can reuse this too.)
"""

from datetime import UTC, datetime
from uuid import UUID, uuid4

from pydantic import ValidationError

from app.core.exceptions import AppError
from app.modules.jobs.repository import InMemoryJobRepository
from app.modules.jobs.schemas import JobCreate, JobRead, JobStatus, JobUpdate


class JobNotFoundError(AppError):
    status_code = 404
    code = "JOB_NOT_FOUND"
    message = "Job description not found"


class InvalidJobError(AppError):
    status_code = 422
    code = "INVALID_JOB"
    message = "Job description is invalid"


def _now() -> datetime:
    return datetime.now(UTC)


class JobService:
    def __init__(self, repository: InMemoryJobRepository) -> None:
        self.repository = repository

    def create(self, data: JobCreate) -> JobRead:
        now = _now()
        job = JobRead(id=uuid4(), created_at=now, updated_at=now, **data.model_dump())
        return self.repository.save(job)

    def list(self, *, status: JobStatus | None = None, q: str | None = None) -> list[JobRead]:
        jobs = self.repository.list_all()
        if status is not None:
            jobs = [job for job in jobs if job.status == status]
        if q:
            jobs = [job for job in jobs if q.lower() in job.title.lower()]
        return jobs

    def get(self, job_id: UUID) -> JobRead:
        job = self.repository.get(job_id)
        if job is None:
            raise JobNotFoundError(details={"job_id": str(job_id)})
        return job

    def update(self, job_id: UUID, changes: JobUpdate) -> JobRead:
        current = self.get(job_id)
        merged = {
            **current.model_dump(),
            **changes.model_dump(exclude_unset=True),  # only fields the client actually sent
            "updated_at": _now(),
        }
        try:
            updated = JobRead.model_validate(merged)  # re-check every rule on the final result
        except ValidationError as error:
            # Leave out `input` (it holds UUID/datetime objects, which aren't JSON) and `ctx`.
            details = error.errors(include_url=False, include_context=False, include_input=False)
            raise InvalidJobError(details=details) from error
        return self.repository.save(updated)

    def delete(self, job_id: UUID) -> None:
        if not self.repository.delete(job_id):
            raise JobNotFoundError(details={"job_id": str(job_id)})
