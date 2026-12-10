"""Auth dependencies: `CurrentUser` (any logged-in user) and role checks (`require_roles`).

Flow: header "Authorization: Bearer <token>" -> decode JWT -> load user -> check active.
"""

from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.exceptions import AppError, ForbiddenError
from app.core.security import decode_token
from app.db.session import DbSession
from app.modules.auth.service import AuthService
from app.modules.users.models import User
from app.modules.users.repository import SqlUserRepository
from app.modules.users.schemas import UserRole

# Reads the Authorization header. auto_error=False: we raise our own error (standard body).
# It also adds the "Authorize" button in /docs where you paste a token.
_bearer = HTTPBearer(auto_error=False)


class NotAuthenticatedError(AppError):
    status_code = 401
    code = "NOT_AUTHENTICATED"
    message = "Missing bearer token"


def get_auth_service(session: DbSession) -> AuthService:
    return AuthService(SqlUserRepository(session))


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]


async def get_current_user(
    service: AuthServiceDep,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
) -> User:
    if credentials is None:
        raise NotAuthenticatedError()
    user_id = decode_token(credentials.credentials, "access")  # refresh tokens are rejected
    return await service.get_active_user(user_id)


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_roles(*allowed: UserRole):
    """Dependency FACTORY: returns a new dependency that only lets `allowed` roles through.

    Like `requireRole("admin")` middleware in Express: the inner function "remembers"
    `allowed` (a closure). Usage: Depends(require_roles(UserRole.ADMIN)).
    """

    async def check_role(user: CurrentUser) -> User:
        if user.role not in allowed:
            raise ForbiddenError()
        return user

    return check_role


AdminUser = Annotated[User, Depends(require_roles(UserRole.ADMIN))]
RecruiterOrAdmin = Annotated[User, Depends(require_roles(UserRole.RECRUITER, UserRole.ADMIN))]
