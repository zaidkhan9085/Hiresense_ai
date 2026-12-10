"""API shapes for users. UserRead NEVER contains the password or its hash."""

import uuid
from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, field_validator


class UserRole(StrEnum):
    ADMIN = "admin"
    RECRUITER = "recruiter"
    VIEWER = "viewer"


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)  # can read a User ORM object

    id: uuid.UUID
    email: str
    full_name: str
    role: UserRole
    is_active: bool
    created_at: datetime
    updated_at: datetime


class UserUpdate(BaseModel):
    """Admin-only changes. Send only what you want to change (PATCH)."""

    role: UserRole | None = None
    is_active: bool | None = None

    @field_validator("role", "is_active")
    @classmethod
    def not_null(cls, value):
        # Omitted field = "don't change it". Sending null is a mistake (columns are NOT NULL).
        if value is None:
            raise ValueError("must not be null; omit the field to leave it unchanged")
        return value


class UserPage(BaseModel):
    """One page of users: like { items, total, page, pageSize } in a typical Node API."""

    items: list[UserRead]
    total: int
    page: int
    page_size: int
