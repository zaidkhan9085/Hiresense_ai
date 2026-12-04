import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.modules.jobs import router as jobs_router
from app.modules.jobs.repository import InMemoryJobRepository
from app.modules.jobs.service import JobService

URL = "/api/v1/job-descriptions"
client = TestClient(app)


@pytest.fixture(autouse=True)  # autouse: runs before EVERY test in this file
def fresh_store(monkeypatch):
    # The router keeps one global service, so tests would see each other's jobs.
    # Swap in an empty one per test. (Step 4's Depends() makes this cleaner.)
    monkeypatch.setattr(jobs_router, "_service", JobService(InMemoryJobRepository()))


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
    assert {"id", "created_at", "updated_at"} <= job.keys()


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
    assert response.json() == {"detail": "Job description not found"}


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
