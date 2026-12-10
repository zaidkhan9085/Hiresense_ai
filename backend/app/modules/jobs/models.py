"""ORM model: the job_descriptions TABLE, written as a Python class (like a Prisma model).

schemas.py = what the API accepts/returns (Pydantic). models.py = what the database stores.
"""

import uuid
from decimal import Decimal

from sqlalchemy import CheckConstraint, Enum, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin
from app.modules.jobs.schemas import EmploymentType, JobStatus


def _enum_column(enum_class: type, name: str) -> Enum:
    # Stored as VARCHAR + CHECK (not a native PostgreSQL ENUM): adding a value later is easy.
    return Enum(
        enum_class,
        name=name,
        native_enum=False,
        create_constraint=True,
        length=20,
        values_callable=lambda e: [member.value for member in e],  # store "open", not "OPEN"
    )


class JobDescription(TimestampMixin, Base):
    __tablename__ = "job_descriptions"
    __table_args__ = (
        CheckConstraint(
            "min_experience_years IS NULL OR max_experience_years IS NULL "
            "OR min_experience_years <= max_experience_years",
            name="experience_range",  # -> ck_job_descriptions_experience_range
        ),
    )

    # Mapped[T] = the Python type; mapped_column(...) = the SQL column details
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text)
    location: Mapped[str | None] = mapped_column(String(150))  # `| None` -> NULL allowed
    employment_type: Mapped[EmploymentType | None] = mapped_column(
        _enum_column(EmploymentType, "employment_type")
    )
    min_experience_years: Mapped[Decimal | None] = mapped_column(Numeric(4, 1))
    max_experience_years: Mapped[Decimal | None] = mapped_column(Numeric(4, 1))
    status: Mapped[JobStatus] = mapped_column(
        _enum_column(JobStatus, "job_status"),
        default=JobStatus.DRAFT,
        server_default=JobStatus.DRAFT.value,
        index=True,
    )
    # Who created the job. RESTRICT: a user who owns jobs can't be deleted (deactivate instead).
    created_by: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"), index=True
    )
