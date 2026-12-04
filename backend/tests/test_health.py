from fastapi.testclient import TestClient

from app import __version__
from app.main import app

# TestClient calls the app in-process (no real server), like Supertest in Node.
client = TestClient(app)


def test_health_returns_ok_and_version():
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": __version__}


def test_unknown_route_returns_404():
    assert client.get("/api/v1/does-not-exist").status_code == 404


def test_openapi_docs_include_health_endpoint():
    assert client.get("/docs").status_code == 200
    assert "/api/v1/health" in client.get("/openapi.json").json()["paths"]
