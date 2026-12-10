"""Password hashing (pwdlib + Argon2) and JWT tokens (PyJWT). See TD-024 and TD-025.

No FastAPI and no database here: plain functions, easy to test and to reuse in Celery later.
"""

import uuid
from datetime import UTC, datetime, timedelta
from typing import Literal

import jwt
from pwdlib import PasswordHash

from app.core.config import get_settings
from app.core.exceptions import AppError

TokenType = Literal["access", "refresh"]

# Argon2 with pwdlib's recommended settings (like `bcrypt.hash` in Node, but stronger).
_password_hash = PasswordHash.recommended()


class InvalidTokenError(AppError):
    status_code = 401
    code = "INVALID_TOKEN"
    message = "Token is invalid or expired"


# --- passwords ----------------------------------------------------------------------------


def hash_password(password: str) -> str:
    # Each call adds a random salt, so the same password gives a different hash every time.
    return _password_hash.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return _password_hash.verify(password, password_hash)


# A real Argon2 hash of a random value. Login checks against it when the email is unknown,
# so "no such user" takes as long as "wrong password" (attackers can't time the difference).
DUMMY_PASSWORD_HASH = hash_password(uuid.uuid4().hex)


# --- JWT ----------------------------------------------------------------------------------


def create_token(user_id: uuid.UUID, token_type: TokenType) -> str:
    settings = get_settings()
    now = datetime.now(UTC)
    if token_type == "access":
        lifetime = timedelta(minutes=settings.access_token_minutes)
    else:
        lifetime = timedelta(days=settings.refresh_token_days)

    claims = {
        "sub": str(user_id),  # subject = who this token is about
        "type": token_type,  # so a refresh token can't be used as an access token
        "iat": now,  # issued at
        "exp": now + lifetime,  # expiry: PyJWT rejects the token after this
        "jti": uuid.uuid4().hex,  # unique id per token (useful for revoking later)
    }
    secret = settings.jwt_secret.get_secret_value()
    return jwt.encode(claims, secret, algorithm=settings.jwt_algorithm)


def decode_token(token: str, expected_type: TokenType) -> uuid.UUID:
    """Return the user id inside a valid token of the expected type, else InvalidTokenError."""
    settings = get_settings()
    try:
        claims = jwt.decode(
            token,
            settings.jwt_secret.get_secret_value(),
            algorithms=[settings.jwt_algorithm],  # a fixed list: never trust the token's header
            options={"require": ["sub", "type", "exp", "iat"]},
        )
        if claims["type"] != expected_type:
            raise InvalidTokenError()
        return uuid.UUID(claims["sub"])
    except (jwt.InvalidTokenError, ValueError) as error:  # expired, bad signature, bad sub...
        raise InvalidTokenError() from error
