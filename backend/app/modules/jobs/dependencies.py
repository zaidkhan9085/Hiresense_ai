"""Dependencies for the jobs module: functions FastAPI calls to build what an endpoint needs.

Chain:  endpoint -> get_job_service() -> get_job_repository() -> get_db_session()
One database session per request, shared by everything in that request.
"""

from typing import Annotated

from fastapi import Depends

from app.db.session import DbSession
from app.modules.jobs.repository import SqlJobRepository
from app.modules.jobs.service import JobService


def get_job_repository(session: DbSession) -> SqlJobRepository:
    return SqlJobRepository(session)


def get_job_service(
    repository: Annotated[SqlJobRepository, Depends(get_job_repository)],
) -> JobService:
    return JobService(repository)


# Reusable alias: an endpoint writes `service: JobServiceDep` instead of the long form.
JobServiceDep = Annotated[JobService, Depends(get_job_service)]
