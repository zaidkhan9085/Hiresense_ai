"""API tests for /auth: register, login, refresh, me. Real test database, emptied per test."""

import asyncio

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select, update

from app.db.session import SessionFactory
from app.main import app
from app.modules.users.models import User

URL = "/api/v1/auth"
client = TestClient(app)

pytestmark = pytest.mark.usefixtures("clean_db")

# Synthetic test data only.
PASSWORD = "S3cure-test-pass"


def register(email="asha.recruiter@example.com", password=PASSWORD, full_name="Asha Test"):
    return client.post(
        f"{URL}/register", json={"email": email, "password": password, "full_name": full_name}
    )


def login(email="asha.recruiter@example.com", password=PASSWORD):
    return client.post(f"{URL}/login", json={"email": email, "password": password})


def bearer(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def run_db(coro_fn):
    """Run a small async DB helper from a sync test."""

    async def runner():
        async with SessionFactory() as session:
            result = await coro_fn(session)
            await session.commit()
            return result

    return asyncio.run(runner())


# --- register -----------------------------------------------------------------------------


def test_register_returns_201_without_password_and_default_role():
    response = register(email="Asha.Recruiter@Example.COM", full_name="  Asha Test ")

    assert response.status_code == 201, response.text
    body = response.json()
    assert body["email"] == "asha.recruiter@example.com"  # stored lower-case
    assert body["full_name"] == "Asha Test"  # stripped
    assert body["role"] == "recruiter"
    assert body["is_active"] is True
    assert "password" not in body and "hashed_password" not in body


def test_register_stores_a_hash_not_the_password():
    register()
    user = run_db(lambda s: s.scalar(select(User)))
    assert user.hashed_password.startswith("$argon2")
    assert PASSWORD not in user.hashed_password


def test_register_ignores_a_role_sent_by_the_client():
    response = client.post(
        f"{URL}/register",
        json={"email": "x@example.com", "password": PASSWORD, "full_name": "X", "role": "admin"},
    )
    assert response.status_code == 201
    assert response.json()["role"] == "recruiter"


def test_register_duplicate_email_any_case_returns_409():
    register()
    response = register(email="ASHA.RECRUITER@example.com")
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "EMAIL_ALREADY_REGISTERED"


@pytest.mark.parametrize(
    "payload_change",
    [{"email": "not-an-email"}, {"password": "short"}, {"full_name": "   "}],
)
def test_register_rejects_invalid_input(payload_change):
    payload = {"email": "a@example.com", "password": PASSWORD, "full_name": "A"} | payload_change
    response = client.post(f"{URL}/register", json=payload)
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


# --- login --------------------------------------------------------------------------------


def test_login_returns_access_and_refresh_tokens():
    register()
    response = login(email="Asha.Recruiter@example.com")  # email is case-insensitive

    assert response.status_code == 200, response.text
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"] and body["refresh_token"]
    assert body["access_token"] != body["refresh_token"]


def test_wrong_password_and_unknown_email_give_the_same_401():
    register()
    wrong_password = login(password="not-the-password")
    unknown_email = login(email="nobody@example.com")

    assert wrong_password.status_code == unknown_email.status_code == 401
    assert wrong_password.json() == unknown_email.json()  # no hint which one was wrong
    assert wrong_password.json()["error"]["code"] == "INVALID_CREDENTIALS"


def test_inactive_user_cannot_log_in():
    register()
    run_db(lambda s: s.execute(update(User).values(is_active=False)))
    response = login()
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "USER_INACTIVE"


# --- me -----------------------------------------------------------------------------------


def test_me_returns_the_logged_in_user():
    register()
    tokens = login().json()

    response = client.get(f"{URL}/me", headers=bearer(tokens["access_token"]))

    assert response.status_code == 200
    assert response.json()["email"] == "asha.recruiter@example.com"
    assert "hashed_password" not in response.json()


def test_me_without_token_returns_401():
    response = client.get(f"{URL}/me")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "NOT_AUTHENTICATED"


@pytest.mark.parametrize("token", ["garbage", "a.b.c"])
def test_me_with_invalid_token_returns_401(token):
    response = client.get(f"{URL}/me", headers=bearer(token))
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "INVALID_TOKEN"


def test_me_rejects_a_refresh_token():
    register()
    tokens = login().json()
    response = client.get(f"{URL}/me", headers=bearer(tokens["refresh_token"]))
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "INVALID_TOKEN"


def test_me_after_user_is_deleted_returns_401():
    register()
    tokens = login().json()
    run_db(lambda s: s.execute(User.__table__.delete()))
    response = client.get(f"{URL}/me", headers=bearer(tokens["access_token"]))
    assert response.status_code == 401


# --- refresh ------------------------------------------------------------------------------


def test_refresh_returns_a_new_working_access_token():
    register()
    tokens = login().json()

    response = client.post(f"{URL}/refresh", json={"refresh_token": tokens["refresh_token"]})

    assert response.status_code == 200, response.text
    new_access = response.json()["access_token"]
    assert client.get(f"{URL}/me", headers=bearer(new_access)).status_code == 200


def test_refresh_rejects_an_access_token():
    register()
    tokens = login().json()
    response = client.post(f"{URL}/refresh", json={"refresh_token": tokens["access_token"]})
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "INVALID_TOKEN"
