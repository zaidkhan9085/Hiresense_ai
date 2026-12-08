from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app import __version__
from app.db.session import get_db_session
from app.main import app

# TestClient calls the app in-process (no real server), like Supertest in Node.
client = TestClient(app)


def test_health_returns_ok_version_and_database():
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": __version__, "database": "ok"}


def test_health_reports_503_when_database_is_down():
    # Swap the DB session for one pointing at a port where nothing is listening.
    broken_engine = create_async_engine(
        "postgresql+asyncpg://nobody@127.0.0.1:1/nothing", poolclass=NullPool
    )

    async def broken_session():
        async with async_sessionmaker(broken_engine)() as session:
            yield session

    app.dependency_overrides[get_db_session] = broken_session
    try:
        response = client.get("/api/v1/health")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 503
    assert response.json()["database"] == "unavailable"


def test_unknown_route_returns_404():
    assert client.get("/api/v1/does-not-exist").status_code == 404


def test_openapi_docs_include_health_endpoint():
    assert client.get("/docs").status_code == 200
    assert "/api/v1/health" in client.get("/openapi.json").json()["paths"]
