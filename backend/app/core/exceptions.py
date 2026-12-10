"""Base error for the whole app. Plain Python (no FastAPI), so services can raise it freely.

A service raises e.g. JobNotFoundError; one handler in app/core/errors.py turns ANY AppError
into the standard JSON body. Routers no longer need try/except.
"""

from typing import Any


class AppError(Exception):
    status_code: int = 400  # the HTTP status to use if this reaches the API
    code: str = "APP_ERROR"  # stable, machine-readable name for frontends
    message: str = "Something went wrong"

    def __init__(self, message: str | None = None, details: Any = None) -> None:
        self.message = message or self.message
        self.details = details
        super().__init__(self.message)


class ForbiddenError(AppError):
    """Logged in, but not allowed (wrong role, or not the owner). 401 = who are you? 403 = no."""

    status_code = 403
    code = "FORBIDDEN"
    message = "You do not have permission to do this"
