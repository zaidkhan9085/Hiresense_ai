"""HTTP layer for auth: register, login, refresh, me."""

from fastapi import APIRouter
from fastapi import status as http_status

from app.modules.auth.dependencies import AuthServiceDep, CurrentUser
from app.modules.auth.schemas import (
    AccessToken,
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    TokenPair,
)
from app.modules.users.schemas import UserRead

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", status_code=http_status.HTTP_201_CREATED)
async def register(data: RegisterRequest, service: AuthServiceDep) -> UserRead:
    return await service.register(data)


@router.post("/login")
async def login(data: LoginRequest, service: AuthServiceDep) -> TokenPair:
    return await service.login(data)


@router.post("/refresh")
async def refresh(data: RefreshRequest, service: AuthServiceDep) -> AccessToken:
    return await service.refresh(data.refresh_token)


@router.get("/me")
async def me(user: CurrentUser) -> UserRead:
    # The return type UserRead filters the ORM User: hashed_password never leaves the API.
    return UserRead.model_validate(user)
