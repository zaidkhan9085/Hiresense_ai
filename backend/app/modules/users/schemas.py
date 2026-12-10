"""API shapes for users. UserRead NEVER contains the password or its hash."""

import uuid
from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict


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
