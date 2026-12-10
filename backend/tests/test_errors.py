"""Every error must come back in the standard shape: {"error": {"code", "message", "details"}}."""

import logging

import pytest
from factories import create_user_headers
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.errors import register_exception_handlers
from app.core.exceptions import AppError
from app.main import app

client = TestClient(app)
JOBS = "/api/v1/job-descriptions"


@pytest.fixture
def recruiter_headers(clean_db):
    """Job endpoints need a logged-in user since Phase 3 Step 4."""
    return create_user_headers("recruiter")[1]


def test_unknown_route_uses_standard_shape():
    response = client.get("/api/v1/does-not-exist")

    assert response.status_code == 404
    assert response.json() == {
        "error": {"code": "NOT_FOUND", "message": "Not Found", "details": None}
    }


def test_wrong_method_returns_405():
    response = client.put("/api/v1/health")
    assert response.status_code == 405
    assert response.json()["error"]["code"] == "METHOD_NOT_ALLOWED"


def test_validation_error_lists_fields_and_never_echoes_input(recruiter_headers):
    secret = "candidate phone 98765 43210"
    payload = {"title": "", "description": secret, "location": "x" * 200}
    response = client.post(JOBS, json=payload, headers=recruiter_headers)

    error = response.json()["error"]
    assert response.status_code == 422
    assert error["code"] == "VALIDATION_ERROR"
    assert {tuple(d["loc"]) for d in error["details"]} == {
        ("body", "title"),
        ("body", "location"),
    }
    assert secret not in response.text  # privacy: no input echoed back


def test_domain_error_from_service_becomes_404(recruiter_headers):
    url = f"{JOBS}/00000000-0000-0000-0000-000000000000"
    response = client.get(url, headers=recruiter_headers)

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "JOB_NOT_FOUND"
    assert response.json()["error"]["details"] == {"job_id": "00000000-0000-0000-0000-000000000000"}


# A small separate app, so test-only routes don't leak into the real one.
errors_app = FastAPI()
register_exception_handlers(errors_app)


class QuotaExceededError(AppError):
    status_code = 429
    code = "QUOTA_EXCEEDED"
    message = "Too many requests"


@errors_app.get("/custom-error")
def raise_custom_error():
    raise QuotaExceededError()


@errors_app.get("/bug")
def raise_bug():
    return 1 / 0


def test_any_app_error_subclass_is_handled_automatically():
    response = TestClient(errors_app).get("/custom-error")
    assert response.status_code == 429
    assert response.json()["error"]["code"] == "QUOTA_EXCEEDED"


def test_unexpected_bug_returns_safe_500_and_is_logged(caplog):
    # raise_server_exceptions=False: behave like a real server instead of re-raising in the test
    bug_client = TestClient(errors_app, raise_server_exceptions=False)

    with caplog.at_level(logging.ERROR):
        response = bug_client.get("/bug")

    assert response.status_code == 500
    assert response.json()["error"] == {
        "code": "INTERNAL_ERROR",
        "message": "An unexpected error occurred",
        "details": None,
    }
    assert "ZeroDivisionError" not in response.text  # no internals leaked to the client
    assert "Unhandled error on GET /bug" in caplog.text  # but we can debug it from the logs
