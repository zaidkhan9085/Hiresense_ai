"""Admin-only user management. Every endpoint here needs the admin role."""

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.db.session import DbSession
from app.modules.auth.dependencies import AdminUser, require_roles
from app.modules.users.repository import SqlUserRepository
from app.modules.users.schemas import UserPage, UserRead, UserRole, UserUpdate
from app.modules.users.service import UserService

router = APIRouter(
    prefix="/users",
    tags=["users"],
    dependencies=[Depends(require_roles(UserRole.ADMIN))],  # 401 no token, 403 not admin
)


def get_user_service(session: DbSession) -> UserService:
    return UserService(SqlUserRepository(session))


UserServiceDep = Annotated[UserService, Depends(get_user_service)]


@router.get("")
async def list_users(
    service: UserServiceDep,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> UserPage:
    return await service.list(page=page, page_size=page_size)


@router.patch("/{user_id}")
async def update_user(
    user_id: uuid.UUID, changes: UserUpdate, service: UserServiceDep, admin: AdminUser
) -> UserRead:
    return await service.update(user_id, changes, actor=admin)
