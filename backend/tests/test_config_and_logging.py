import logging

import pytest
from factories import create_user_headers
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.core.config import Settings
from app.main import app


def test_defaults_without_environment_variables(monkeypatch):
    monkeypatch.delenv("HIRESENSE_LOG_LEVEL", raising=False)
    settings = Settings(_env_file=None)  # ignore any local .env so the test is predictable

    assert settings.app_name == "HireSense AI"
    assert settings.log_level == "INFO"


def test_environment_variable_overrides_default(monkeypatch):
    monkeypatch.setenv("HIRESENSE_LOG_LEVEL", "DEBUG")  # like process.env.X = "..." for one test
    assert Settings(_env_file=None).log_level == "DEBUG"


def test_invalid_value_fails_fast_at_startup(monkeypatch):
    monkeypatch.setenv("HIRESENSE_ENVIRONMENT", "staging")  # not an allowed value
    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_each_request_is_logged_without_query_string(caplog, clean_db):
    _, headers = create_user_headers("viewer")
    with caplog.at_level(logging.INFO, logger="app.requests"):
        TestClient(app).get(
            "/api/v1/job-descriptions", params={"q": "secret-search"}, headers=headers
        )

    # Only our app's request log (the test client logs the full URL itself; that's not ours).
    app_logs = " ".join(r.getMessage() for r in caplog.records if r.name == "app.requests")
    assert "GET /api/v1/job-descriptions -> 200" in app_logs
    assert "secret-search" not in app_logs


def test_missing_database_url_fails_fast(monkeypatch):
    monkeypatch.delenv("HIRESENSE_DATABASE_URL", raising=False)
    with pytest.raises(ValidationError, match="database_url"):
        Settings(_env_file=None)
