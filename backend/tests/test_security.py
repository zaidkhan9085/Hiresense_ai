"""Unit tests for password hashing and JWT helpers (no database, no HTTP)."""

import uuid
from datetime import UTC, datetime, timedelta

import jwt
import pytest

from app.core.config import get_settings
from app.core.security import (
    InvalidTokenError,
    create_token,
    decode_token,
    hash_password,
    verify_password,
)


def test_hash_is_not_the_password_and_verifies():
    hashed = hash_password("correct horse battery")
    assert hashed != "correct horse battery"
    assert hashed.startswith("$argon2")
    assert verify_password("correct horse battery", hashed)
    assert not verify_password("wrong password", hashed)


def test_same_password_gives_different_hashes():
    # Random salt per hash: two users with the same password don't share a hash.
    assert hash_password("same-password") != hash_password("same-password")


def test_token_round_trip_returns_user_id():
    user_id = uuid.uuid4()
    assert decode_token(create_token(user_id, "access"), "access") == user_id
    assert decode_token(create_token(user_id, "refresh"), "refresh") == user_id


def test_refresh_token_is_rejected_where_access_token_is_expected():
    with pytest.raises(InvalidTokenError):
        decode_token(create_token(uuid.uuid4(), "refresh"), "access")


def test_tampered_token_is_rejected():
    token = create_token(uuid.uuid4(), "access")
    with pytest.raises(InvalidTokenError):
        decode_token(token[:-2] + ("aa" if token[-2:] != "aa" else "bb"), "access")


def _token_with(secret: str, **claim_overrides) -> str:
    now = datetime.now(UTC)
    claims = {"sub": str(uuid.uuid4()), "type": "access", "iat": now, "exp": now + timedelta(1)}
    claims.update(claim_overrides)
    return jwt.encode(claims, secret, algorithm="HS256")


def test_expired_token_is_rejected():
    secret = get_settings().jwt_secret.get_secret_value()
    expired = _token_with(secret, exp=datetime.now(UTC) - timedelta(seconds=1))
    with pytest.raises(InvalidTokenError):
        decode_token(expired, "access")


def test_token_signed_with_another_secret_is_rejected():
    with pytest.raises(InvalidTokenError):
        decode_token(_token_with("some-other-secret-that-is-long-enough-123456"), "access")


def test_token_with_non_uuid_subject_is_rejected():
    secret = get_settings().jwt_secret.get_secret_value()
    with pytest.raises(InvalidTokenError):
        decode_token(_token_with(secret, sub="not-a-uuid"), "access")
