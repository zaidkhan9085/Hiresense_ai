"""HTTP layer for job descriptions: parse the request, call the service, return the response.

No try/except needed: JobNotFoundError / InvalidJobError are AppErrors, and the handlers in
app/core/errors.py turn them into 404 / 422 responses automatically.
"""

from uuid import UUID

from fastapi import APIRouter
from fastapi import status as http_status  # 201, 204... (renamed: `status` is also a query param)

from app.modules.jobs.dependencies import JobServiceDep
from app.modules.jobs.schemas import JobCreate, JobRead, JobStatus, JobUpdate

router = APIRouter(prefix="/job-descriptions", tags=["job-descriptions"])


@router.post("", status_code=http_status.HTTP_201_CREATED)
def create_job(data: JobCreate, service: JobServiceDep) -> JobRead:
    # `data` comes from the JSON body; `service` is built by FastAPI via Depends
    return service.create(data)


@router.get("")
def list_jobs(
    service: JobServiceDep, status: JobStatus | None = None, q: str | None = None
) -> list[JobRead]:
    # Parameters not in the path become query params: /job-descriptions?status=open&q=python
    return service.list(status=status, q=q)


@router.get("/{job_id}")
def get_job(job_id: UUID, service: JobServiceDep) -> JobRead:  # job_id: from the path
    return service.get(job_id)


@router.patch("/{job_id}")
def update_job(job_id: UUID, changes: JobUpdate, service: JobServiceDep) -> JobRead:
    return service.update(job_id, changes)


@router.delete("/{job_id}", status_code=http_status.HTTP_204_NO_CONTENT)
def delete_job(job_id: UUID, service: JobServiceDep) -> None:
    service.delete(job_id)
