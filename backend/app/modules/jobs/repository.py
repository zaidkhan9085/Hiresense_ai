"""Data access for job descriptions. In memory for Phase 2; PostgreSQL replaces it in Phase 3.

Only storage here, no business rules, so swapping the storage later doesn't touch the rules.
"""

from uuid import UUID

from app.modules.jobs.schemas import JobRead


class InMemoryJobRepository:
    def __init__(self) -> None:
        self._jobs: dict[UUID, JobRead] = {}  # "_" = internal, use the methods instead

    def save(self, job: JobRead) -> JobRead:
        """Insert or replace (same id = replace)."""
        self._jobs[job.id] = job
        return job

    def get(self, job_id: UUID) -> JobRead | None:
        return self._jobs.get(job_id)  # None if missing; [] would raise KeyError

    def list_all(self) -> list[JobRead]:
        return list(self._jobs.values())  # dicts keep insertion order

    def delete(self, job_id: UUID) -> bool:
        """True if something was deleted."""
        return self._jobs.pop(job_id, None) is not None
