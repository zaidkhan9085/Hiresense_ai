"""Pydantic schemas: the shapes of data going in and out of the job description API.

JobCreate  -> body of POST   (what the client sends)
JobUpdate  -> body of PATCH  (every field optional)
JobRead    -> every response (adds id and timestamps)
"""

from datetime import datetime
from enum import StrEnum
from typing import Self
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


class EmploymentType(StrEnum):  # like a TS union: "full_time" | "part_time" | ...
    FULL_TIME = "full_time"
    PART_TIME = "part_time"
    CONTRACT = "contract"
    INTERNSHIP = "internship"


class JobStatus(StrEnum):
    DRAFT = "draft"
    OPEN = "open"
    CLOSED = "closed"


class JobBase(BaseModel):
    """Fields shared by create and read, with their validation rules (like a Zod schema)."""

    model_config = ConfigDict(str_strip_whitespace=True)  # "  Dev  " -> "Dev", "   " -> ""

    title: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1)
    location: str | None = Field(default=None, max_length=150)
    employment_type: EmploymentType | None = None
    min_experience_years: float | None = Field(default=None, ge=0, le=60)
    max_experience_years: float | None = Field(default=None, ge=0, le=60)
    status: JobStatus = JobStatus.DRAFT

    @model_validator(mode="after")  # runs after the single-field checks pass
    def check_experience_range(self) -> Self:
        low, high = self.min_experience_years, self.max_experience_years
        if low is not None and high is not None and low > high:
            raise ValueError("min_experience_years must be less than or equal to max")
        return self


class JobCreate(JobBase):
    pass


class JobUpdate(BaseModel):
    """PATCH body: send only what changes. Rules are re-checked on the merged result."""

    model_config = ConfigDict(str_strip_whitespace=True)

    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, min_length=1)
    location: str | None = Field(default=None, max_length=150)
    employment_type: EmploymentType | None = None
    min_experience_years: float | None = Field(default=None, ge=0, le=60)
    max_experience_years: float | None = Field(default=None, ge=0, le=60)
    status: JobStatus | None = None


class JobRead(JobBase):
    # from_attributes: build it from an ORM object (job.title) instead of only from a dict.
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_by: UUID  # set by the server from the token, never by the client
    created_at: datetime
    updated_at: datetime
