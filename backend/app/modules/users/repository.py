"""Data access for users: SQL only, no business rules (same pattern as SqlJobRepository)."""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.users.models import User


class SqlUserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    def add(self, user: User) -> None:
        self.session.add(user)  # staged only; INSERT happens on commit

    async def get(self, user_id: uuid.UUID) -> User | None:
        return await self.session.get(User, user_id)

    async def get_by_email(self, email: str) -> User | None:
        return await self.session.scalar(select(User).where(User.email == email.lower()))

    async def commit_and_refresh(self, user: User) -> None:
        await self.session.commit()
        await self.session.refresh(user)

    async def rollback(self) -> None:
        await self.session.rollback()
