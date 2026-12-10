"""Data access for job descriptions: SQL queries only, no business rules.

Every method is `async` because talking to PostgreSQL is I/O: while we wait for the
database, the event loop serves other requests.
"""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.jobs.models import JobDescription
from app.modules.jobs.schemas import JobStatus


class SqlJobRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    def add(self, job: JobDescription) -> None:
        # Plain def: add() only stages the object in memory, no database I/O happens yet.
        # The INSERT is sent later, on commit.
        self.session.add(job)

    async def get(self, job_id: UUID) -> JobDescription | None:
        return await self.session.get(JobDescription, job_id)  # by primary key; None if missing

    async def list(
        self, *, status: JobStatus | None = None, q: str | None = None
    ) -> list[JobDescription]:
        # Build the query step by step, like a query builder (Knex / Prisma `where`).
        query = select(JobDescription).order_by(JobDescription.created_at, JobDescription.id)
        if status is not None:
            query = query.where(JobDescription.status == status)
        if q:
            query = query.where(JobDescription.title.ilike(f"%{q}%"))  # case-insensitive LIKE
        result = await self.session.scalars(query)  # SQL runs here
        return list(result)

    async def delete(self, job: JobDescription) -> None:
        await self.session.delete(job)

    async def commit_and_refresh(self, job: JobDescription | None = None) -> None:
        """Save the transaction. Refresh reloads values the DATABASE set (created_at...)."""
        await self.session.commit()
        if job is not None:
            await self.session.refresh(job)
