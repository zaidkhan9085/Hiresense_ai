"""Register, login and refresh. Raises AppError subclasses; no FastAPI imports.

Argon2 is SLOW on purpose (~tens of ms of CPU) so brute force is expensive. That is blocking
work, so inside `async def` we run it with `asyncio.to_thread` (cheat sheet #13): the event
loop keeps serving other requests meanwhile.
"""

import asyncio
import uuid

from sqlalchemy.exc import IntegrityError

from app.core.exceptions import AppError
from app.core.security import (
    DUMMY_PASSWORD_HASH,
    InvalidTokenError,
    create_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.modules.auth.schemas import AccessToken, LoginRequest, RegisterRequest, TokenPair
from app.modules.users.models import User
from app.modules.users.repository import SqlUserRepository
from app.modules.users.schemas import UserRead


class EmailAlreadyRegisteredError(AppError):
    status_code = 409
    code = "EMAIL_ALREADY_REGISTERED"
    message = "An account with this email already exists"


class InvalidCredentialsError(AppError):
    status_code = 401
    code = "INVALID_CREDENTIALS"
    message = "Email or password is incorrect"  # same message for both: don't reveal which


class InactiveUserError(AppError):
    status_code = 403
    code = "USER_INACTIVE"
    message = "This account is disabled"


class AuthService:
    def __init__(self, users: SqlUserRepository) -> None:
        self.users = users

    async def register(self, data: RegisterRequest) -> UserRead:
        email = data.email.lower()
        if await self.users.get_by_email(email) is not None:
            raise EmailAlreadyRegisteredError()

        user = User(
            email=email,
            hashed_password=await asyncio.to_thread(hash_password, data.password),
            full_name=data.full_name,
        )  # role: database default (recruiter); the client can't choose it
        self.users.add(user)
        try:
            await self.users.commit_and_refresh(user)
        except IntegrityError as error:
            # Two sign-ups with the same email at the same moment: the UNIQUE constraint wins.
            await self.users.rollback()
            raise EmailAlreadyRegisteredError() from error
        return UserRead.model_validate(user)

    async def login(self, data: LoginRequest) -> TokenPair:
        user = await self.users.get_by_email(data.email)
        # Always run ONE hash check, even for an unknown email, so both cases take equal time.
        password_hash = user.hashed_password if user else DUMMY_PASSWORD_HASH
        password_ok = await asyncio.to_thread(verify_password, data.password, password_hash)

        if user is None or not password_ok:
            raise InvalidCredentialsError()
        if not user.is_active:
            raise InactiveUserError()
        return TokenPair(
            access_token=create_token(user.id, "access"),
            refresh_token=create_token(user.id, "refresh"),
        )

    async def refresh(self, refresh_token: str) -> AccessToken:
        user = await self.get_active_user(decode_token(refresh_token, "refresh"))
        return AccessToken(access_token=create_token(user.id, "access"))

    async def get_active_user(self, user_id: uuid.UUID) -> User:
        """Used by refresh and get_current_user: the token's user must exist and be active."""
        user = await self.users.get(user_id)
        if user is None:  # valid token, but the user was deleted
            raise InvalidTokenError()
        if not user.is_active:
            raise InactiveUserError()
        return user
