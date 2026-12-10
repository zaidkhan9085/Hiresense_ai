"""ORM model: the users table. The password is stored ONLY as an Argon2 hash."""

import uuid

from sqlalchemy import Boolean, Enum, String, true
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin
from app.modules.users.schemas import UserRole


class User(TimestampMixin, Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    email: Mapped[str] = mapped_column(String(255), unique=True)  # always stored lower-case
    hashed_password: Mapped[str] = mapped_column(String(255))
    full_name: Mapped[str] = mapped_column(String(150))
    role: Mapped[UserRole] = mapped_column(
        Enum(
            UserRole,
            name="user_role",
            native_enum=False,  # VARCHAR + CHECK, same as the job enums
            create_constraint=True,
            length=20,
            values_callable=lambda e: [member.value for member in e],
        ),
        default=UserRole.RECRUITER,
        server_default=UserRole.RECRUITER.value,
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=true())
