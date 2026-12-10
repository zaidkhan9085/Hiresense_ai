"""Admin user management: list users, change a user's role or active flag."""

import uuid

from app.core.exceptions import AppError
from app.modules.users.models import User
from app.modules.users.repository import SqlUserRepository
from app.modules.users.schemas import UserPage, UserRead, UserUpdate


class UserNotFoundError(AppError):
    status_code = 404
    code = "USER_NOT_FOUND"
    message = "User not found"


class CannotChangeOwnAccountError(AppError):
    status_code = 409
    code = "CANNOT_CHANGE_OWN_ACCOUNT"
    message = "Admins cannot change their own role or deactivate themselves"


class UserService:
    def __init__(self, users: SqlUserRepository) -> None:
        self.users = users

    async def list(self, *, page: int, page_size: int) -> UserPage:
        users, total = await self.users.list_page(offset=(page - 1) * page_size, limit=page_size)
        return UserPage(
            items=[UserRead.model_validate(u) for u in users],
            total=total,
            page=page,
            page_size=page_size,
        )

    async def update(self, user_id: uuid.UUID, changes: UserUpdate, actor: User) -> UserRead:
        user = await self.users.get(user_id)
        if user is None:
            raise UserNotFoundError(details={"user_id": str(user_id)})

        sent = changes.model_dump(exclude_unset=True)
        # Safety rule: an admin can't lock themselves out (demote or deactivate own account),
        # otherwise the last admin could leave the system with nobody able to fix it.
        if user.id == actor.id and sent:
            raise CannotChangeOwnAccountError()

        for field, value in sent.items():
            setattr(user, field, value)
        await self.users.commit_and_refresh(user)
        return UserRead.model_validate(user)
