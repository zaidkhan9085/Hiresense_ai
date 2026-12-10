"""API tests for admin user management (/users) and role checks."""

import pytest
from factories import create_user_headers
from fastapi.testclient import TestClient

from app.main import app

URL = "/api/v1/users"
client = TestClient(app)

pytestmark = pytest.mark.usefixtures("clean_db")


@pytest.fixture
def admin():
    return create_user_headers("admin")  # (user_id, headers)


@pytest.mark.parametrize("role", ["recruiter", "viewer"])
def test_non_admins_get_403(role):
    user_id, headers = create_user_headers(role)
    assert client.get(URL, headers=headers).status_code == 403
    response = client.patch(f"{URL}/{user_id}", json={"role": "admin"}, headers=headers)
    assert response.status_code == 403  # can't promote yourself either


def test_without_token_401():
    assert client.get(URL).status_code == 401


def test_admin_lists_users_with_pagination(admin):
    _, headers = admin
    for _ in range(3):
        create_user_headers("viewer")

    first = client.get(URL, params={"page": 1, "page_size": 2}, headers=headers).json()
    second = client.get(URL, params={"page": 2, "page_size": 2}, headers=headers).json()

    assert first["total"] == second["total"] == 4
    assert len(first["items"]) == 2 and len(second["items"]) == 2
    assert {u["id"] for u in first["items"]}.isdisjoint({u["id"] for u in second["items"]})
    assert all("hashed_password" not in u for u in first["items"])


@pytest.mark.parametrize("params", [{"page": 0}, {"page_size": 101}])
def test_invalid_pagination_returns_422(admin, params):
    assert client.get(URL, params=params, headers=admin[1]).status_code == 422


def test_admin_changes_role_and_deactivates_user(admin):
    _, headers = admin
    target_id, target_headers = create_user_headers("viewer")

    promoted = client.patch(f"{URL}/{target_id}", json={"role": "recruiter"}, headers=headers)
    assert promoted.status_code == 200
    assert promoted.json()["role"] == "recruiter"

    client.patch(f"{URL}/{target_id}", json={"is_active": False}, headers=headers)
    # The deactivated user's still-valid token stops working immediately.
    me = client.get("/api/v1/auth/me", headers=target_headers)
    assert me.status_code == 403
    assert me.json()["error"]["code"] == "USER_INACTIVE"


def test_admin_cannot_change_own_account(admin):
    admin_id, headers = admin
    response = client.patch(f"{URL}/{admin_id}", json={"role": "viewer"}, headers=headers)
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "CANNOT_CHANGE_OWN_ACCOUNT"


def test_null_values_are_rejected(admin):
    target_id, _ = create_user_headers("viewer")
    response = client.patch(f"{URL}/{target_id}", json={"role": None}, headers=admin[1])
    assert response.status_code == 422


def test_unknown_user_returns_404(admin):
    url = f"{URL}/00000000-0000-0000-0000-000000000000"
    response = client.patch(url, json={"role": "viewer"}, headers=admin[1])
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "USER_NOT_FOUND"
