from fastapi.testclient import TestClient

from app.db.session import get_db
from app.main import app
from app.models.job_model import Job


class FakeJob:
    id = 1
    title = "Python Developer"
    company = "Example Co"
    location = "Pune"
    url = "https://example.com/jobs/1"
    description = "Python and FastAPI"
    source = "test"
    match_score = None
    match_reason = None
    created_at = "2026-12-17T10:00:00Z"


def fake_db():
    yield object()


app.dependency_overrides[get_db] = fake_db
client = TestClient(app)


def test_health_endpoint():
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_jobs_list_returns_paged_response(monkeypatch):
    from app.api.v1 import routes_jobs

    monkeypatch.setattr(
        routes_jobs,
        "list_jobs",
        lambda db, page, page_size: ([FakeJob()], 1),
    )

    response = client.get("/api/v1/jobs")

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["title"] == "Python Developer"


def test_ingest_rejects_invalid_url():
    response = client.post(
        "/api/v1/jobs/ingest",
        json={
            "title": "Python Developer",
            "url": "not-a-valid-url",
        },
    )

    assert response.status_code == 422


def test_stats_endpoint(monkeypatch):
    from app.api.v1 import routes_jobs

    monkeypatch.setattr(
        routes_jobs,
        "get_job_stats",
        lambda db: {
            "total_jobs": 4,
            "strong_matches": 2,
            "jobs_today": 1,
        },
    )

    response = client.get("/api/v1/jobs/stats")

    assert response.status_code == 200
    assert response.json()["total_jobs"] == 4