"""HTTP layer for job descriptions: parse the request, call the service, return the response."""

from uuid import UUID

from fastapi import APIRouter, HTTPException
from fastapi import status as http_status  # 201, 404... (renamed: `status` is also a query param)

from app.modules.jobs.dependencies import JobServiceDep
from app.modules.jobs.schemas import JobCreate, JobRead, JobStatus, JobUpdate
from app.modules.jobs.service import InvalidJobError, JobNotFoundError

router = APIRouter(prefix="/job-descriptions", tags=["job-descriptions"])

NOT_FOUND = "Job description not found"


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
    try:
        return service.get(job_id)
    except JobNotFoundError:
        raise HTTPException(http_status.HTTP_404_NOT_FOUND, NOT_FOUND) from None


@router.patch("/{job_id}")
def update_job(job_id: UUID, changes: JobUpdate, service: JobServiceDep) -> JobRead:
    try:
        return service.update(job_id, changes)
    except JobNotFoundError:
        raise HTTPException(http_status.HTTP_404_NOT_FOUND, NOT_FOUND) from None
    except InvalidJobError as error:
        raise HTTPException(http_status.HTTP_422_UNPROCESSABLE_CONTENT, error.errors) from None


@router.delete("/{job_id}", status_code=http_status.HTTP_204_NO_CONTENT)
def delete_job(job_id: UUID, service: JobServiceDep) -> None:
    try:
        service.delete(job_id)
    except JobNotFoundError:
        raise HTTPException(http_status.HTTP_404_NOT_FOUND, NOT_FOUND) from None
