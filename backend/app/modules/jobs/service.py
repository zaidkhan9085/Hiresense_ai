"""Business logic for job descriptions. No FastAPI imports: it raises AppError subclasses,
and the handlers in app/core/errors.py turn them into HTTP responses.
(Later, Celery workers can reuse this too.)

The service decides WHEN to save (commit); the repository only knows HOW to query.
"""

from uuid import UUID

from pydantic import ValidationError

from app.core.exceptions import AppError, ForbiddenError
from app.modules.jobs.models import JobDescription
from app.modules.jobs.repository import SqlJobRepository
from app.modules.jobs.schemas import JobCreate, JobRead, JobStatus, JobUpdate
from app.modules.users.models import User
from app.modules.users.schemas import UserRole


class JobNotFoundError(AppError):
    status_code = 404
    code = "JOB_NOT_FOUND"
    message = "Job description not found"


class InvalidJobError(AppError):
    status_code = 422
    code = "INVALID_JOB"
    message = "Job description is invalid"


class JobService:
    def __init__(self, repository: SqlJobRepository) -> None:
        self.repository = repository

    async def create(self, data: JobCreate, actor: User) -> JobRead:
        # Pydantic schema -> ORM model; the owner comes from the token, not the request body
        job = JobDescription(**data.model_dump(), created_by=actor.id)
        self.repository.add(job)
        await self.repository.commit_and_refresh(job)
        return JobRead.model_validate(job)  # ORM model -> Pydantic schema (from_attributes)

    async def list(self, *, status: JobStatus | None = None, q: str | None = None) -> list[JobRead]:
        jobs = await self.repository.list(status=status, q=q)
        return [JobRead.model_validate(job) for job in jobs]

    async def get(self, job_id: UUID) -> JobRead:
        return JobRead.model_validate(await self._get_model(job_id))

    async def update(self, job_id: UUID, changes: JobUpdate, actor: User) -> JobRead:
        job = await self._get_model(job_id)
        self._ensure_can_modify(job, actor)
        sent = changes.model_dump(exclude_unset=True)  # only fields the client actually sent

        # Check every rule on the would-be result BEFORE touching the database row.
        try:
            JobRead.model_validate({**JobRead.model_validate(job).model_dump(), **sent})
        except ValidationError as error:
            # Leave out `input` (it holds UUID/datetime objects, which aren't JSON) and `ctx`.
            details = error.errors(include_url=False, include_context=False, include_input=False)
            raise InvalidJobError(details=details) from error

        for field, value in sent.items():
            setattr(job, field, value)  # like job[field] = value in JS
        await self.repository.commit_and_refresh(job)  # refresh picks up the new updated_at
        return JobRead.model_validate(job)

    async def delete(self, job_id: UUID, actor: User) -> None:
        job = await self._get_model(job_id)
        self._ensure_can_modify(job, actor)
        await self.repository.delete(job)
        await self.repository.commit_and_refresh()

    async def _get_model(self, job_id: UUID) -> JobDescription:
        job = await self.repository.get(job_id)
        if job is None:
            raise JobNotFoundError(details={"job_id": str(job_id)})
        return job

    @staticmethod
    def _ensure_can_modify(job: JobDescription, actor: User) -> None:
        """Business rule: admins change any job; recruiters only their own; viewers none."""
        if actor.role == UserRole.ADMIN:
            return
        if actor.role == UserRole.RECRUITER and job.created_by == actor.id:
            return
        raise ForbiddenError("Only the job's owner or an admin can change this job")
