import asyncio

import pytest
from factories import create_user_headers
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.db.session import SessionFactory
from app.main import app
from app.modules.jobs.models import JobDescription

URL = "/api/v1/job-descriptions"
client = TestClient(app)

# Every test in this file runs against the real test database, emptied before and after.
pytestmark = pytest.mark.usefixtures("clean_db")


@pytest.fixture(autouse=True)
def logged_in_as_recruiter(clean_db):
    """By default every request is sent as a fresh recruiter (the most common real user)."""
    user_id, headers = create_user_headers("recruiter")
    client.headers.update(headers)
    yield user_id
    client.headers.pop("Authorization", None)


def job_payload(**overrides):
    payload = {
        "title": "Python Backend Developer",
        "description": "Build FastAPI services.",
        "min_experience_years": 2,
        "max_experience_years": 5,
    }
    payload.update(overrides)
    return payload


def create_job(**overrides) -> dict:
    response = client.post(URL, json=job_payload(**overrides))
    assert response.status_code == 201, response.text
    return response.json()


# --- create -------------------------------------------------------------------------------


def test_create_returns_201_with_id_defaults_and_timestamps():
    job = create_job(title="  Data Engineer  ")

    assert job["title"] == "Data Engineer"  # whitespace stripped
    assert job["status"] == "draft"  # default
    assert job["employment_type"] is None
    assert {"id", "created_by", "created_at", "updated_at"} <= job.keys()


@pytest.mark.parametrize(
    "overrides",
    [
        {"title": ""},
        {"title": "   "},  # only spaces -> empty after stripping
        {"description": None},
        {"employment_type": "freelance"},  # not in the enum
        {"min_experience_years": -1},
        {"min_experience_years": 6, "max_experience_years": 3},  # model_validator
    ],
)
def test_create_rejects_invalid_data_with_422(overrides):
    assert client.post(URL, json=job_payload(**overrides)).status_code == 422


# --- list and get ---------------------------------------------------------------------------


def test_list_is_empty_at_start():
    assert client.get(URL).json() == []


def test_list_filters_by_status_and_title_search():
    create_job(title="Python Developer", status="open")
    create_job(title="React Developer", status="open")
    create_job(title="Python Intern", status="draft")

    open_jobs = client.get(URL, params={"status": "open"}).json()
    python_jobs = client.get(URL, params={"q": "PYTHON"}).json()

    assert [j["title"] for j in open_jobs] == ["Python Developer", "React Developer"]
    assert [j["title"] for j in python_jobs] == ["Python Developer", "Python Intern"]


def test_get_by_id():
    job = create_job()
    assert client.get(f"{URL}/{job['id']}").json() == job


def test_get_unknown_id_returns_404():
    response = client.get(f"{URL}/00000000-0000-0000-0000-000000000000")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "JOB_NOT_FOUND"


def test_get_with_invalid_uuid_returns_422():
    assert client.get(f"{URL}/not-a-uuid").status_code == 422


# --- update ---------------------------------------------------------------------------------


def test_patch_changes_only_sent_fields():
    job = create_job()

    response = client.patch(f"{URL}/{job['id']}", json={"status": "open"})

    updated = response.json()
    assert response.status_code == 200
    assert updated["status"] == "open"
    assert updated["title"] == job["title"]  # untouched
    assert updated["updated_at"] > job["updated_at"]  # ISO strings compare in time order


@pytest.mark.parametrize(
    "changes",
    [
        {"max_experience_years": 1},  # now min (2) > max (1)
        {"title": None},  # a required field cannot be cleared
    ],
)
def test_patch_rejects_result_that_breaks_rules(changes):
    job = create_job()
    assert client.patch(f"{URL}/{job['id']}", json=changes).status_code == 422


def test_patch_unknown_id_returns_404():
    url = f"{URL}/00000000-0000-0000-0000-000000000000"
    assert client.patch(url, json={"status": "open"}).status_code == 404


# --- delete ---------------------------------------------------------------------------------


def test_delete_returns_204_then_job_is_gone():
    job = create_job()

    assert client.delete(f"{URL}/{job['id']}").status_code == 204
    assert client.get(f"{URL}/{job['id']}").status_code == 404


def test_delete_unknown_id_returns_404():
    assert client.delete(f"{URL}/00000000-0000-0000-0000-000000000000").status_code == 404


# --- persistence ----------------------------------------------------------------------------


def test_created_job_is_really_stored_in_postgresql():
    job = create_job(title="Stored Job")

    async def load_titles() -> list[str]:
        async with SessionFactory() as session:  # a separate connection, outside the API
            return list(await session.scalars(select(JobDescription.title)))

    assert asyncio.run(load_titles()) == ["Stored Job"]
    assert job["created_at"]  # set by PostgreSQL (server_default=now())


# --- auth and roles (Phase 3 Step 4) ------------------------------------------------------


def test_every_job_endpoint_needs_a_token():
    job = create_job()
    no_auth = {"Authorization": ""}  # overrides the fixture's header for this request
    job_url = f"{URL}/{job['id']}"
    responses = [
        client.get(URL, headers=no_auth),
        client.get(job_url, headers=no_auth),
        client.post(URL, json=job_payload(), headers=no_auth),
        client.patch(job_url, json={"status": "open"}, headers=no_auth),
        client.delete(job_url, headers=no_auth),
    ]
    assert [r.status_code for r in responses] == [401] * 5


def test_created_by_is_the_logged_in_user(logged_in_as_recruiter):
    job = create_job()
    assert job["created_by"] == str(logged_in_as_recruiter)


def test_created_by_in_the_body_is_ignored(logged_in_as_recruiter):
    job = create_job(created_by="00000000-0000-0000-0000-000000000000")
    assert job["created_by"] == str(logged_in_as_recruiter)


def test_viewer_can_read_but_not_write():
    job = create_job()
    _, viewer = create_user_headers("viewer")
    job_url = f"{URL}/{job['id']}"

    assert client.get(URL, headers=viewer).status_code == 200
    assert client.get(job_url, headers=viewer).status_code == 200
    for response in [
        client.post(URL, json=job_payload(), headers=viewer),
        client.patch(job_url, json={"status": "open"}, headers=viewer),
        client.delete(job_url, headers=viewer),
    ]:
        assert response.status_code == 403
        assert response.json()["error"]["code"] == "FORBIDDEN"


def test_recruiter_cannot_change_another_recruiters_job():
    job = create_job()
    _, other = create_user_headers("recruiter")
    job_url = f"{URL}/{job['id']}"

    assert client.patch(job_url, json={"status": "open"}, headers=other).status_code == 403
    assert client.delete(job_url, headers=other).status_code == 403
    assert client.get(job_url).json()["status"] == "draft"  # unchanged


def test_admin_can_change_and_delete_any_job():
    job = create_job()
    _, admin = create_user_headers("admin")
    job_url = f"{URL}/{job['id']}"

    assert client.patch(job_url, json={"status": "open"}, headers=admin).status_code == 200
    assert client.delete(job_url, headers=admin).status_code == 204
