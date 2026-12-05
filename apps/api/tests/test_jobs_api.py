import os

import pytest

os.environ.setdefault("SECRET_KEY", "test-only-key-with-at-least-32-bytes")

from test_health import client, seed_reference_data

from app.auth import create_access_token
from app.job_queue import JobStatus, LocalJobWorker
from app.jobs_api import job_store
from app.worker import build_job_handlers


@pytest.fixture(autouse=True)
def clear_jobs():
    job_store._connection.execute("DELETE FROM jobs")
    job_store._connection.commit()
    yield
    job_store._connection.execute("DELETE FROM jobs")
    job_store._connection.commit()


def job_headers(*scopes: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {create_access_token('test.user', list(scopes))}"}


def test_jobs_create_get_and_idempotency():
    seed_reference_data()
    headers = {**job_headers("jobs:write", "jobs:read"), "Idempotency-Key": "job-1"}
    payload = {"job_type": "risk", "payload": {"inventory_id": 1}}

    first = client.post("/api/v1/jobs", json=payload, headers=headers)
    replay = client.post("/api/v1/jobs", json=payload, headers=headers)

    assert first.status_code == 202
    assert replay.status_code == 202
    assert replay.json()["id"] == first.json()["id"]
    assert (
        client.get(f"/api/v1/jobs/{first.json()['id']}", headers=headers).json()[
            "payload"
        ]
        == payload["payload"]
    )

    conflict = client.post(
        "/api/v1/jobs",
        json={**payload, "payload": {"inventory_id": 2}},
        headers=headers,
    )
    assert conflict.status_code == 409


def test_api_created_job_is_processed_by_registered_worker():
    seed_reference_data()
    created = client.post(
        "/api/v1/jobs",
        json={"job_type": "noop", "payload": {"value": "from-api"}},
        headers=job_headers("jobs:write"),
    )

    processed = LocalJobWorker(job_store, build_job_handlers()).run_once()

    assert created.status_code == 202
    assert processed.status is JobStatus.SUCCEEDED
    assert processed.id == created.json()["id"]
    assert processed.result == {"status": "ok", "value": "from-api"}


def test_jobs_api_accepts_registered_health_check_and_rejects_arbitrary_types():
    seed_reference_data()
    headers = job_headers("jobs:write")

    accepted = client.post(
        "/api/v1/jobs",
        json={"job_type": "health_check", "payload": {}},
        headers=headers,
    )
    rejected = client.post(
        "/api/v1/jobs", json={"job_type": "run_shell", "payload": {}}, headers=headers
    )

    assert accepted.status_code == 202
    assert rejected.status_code == 422


def test_jobs_are_scoped_to_the_owner():
    seed_reference_data()
    created = client.post(
        "/api/v1/jobs",
        json={"job_type": "risk", "payload": {}},
        headers=job_headers("jobs:write"),
    )
    assert created.status_code == 202

    foreign = create_access_token("other.user", ["jobs:read"])
    assert (
        client.get(
            f"/api/v1/jobs/{created.json()['id']}",
            headers={"Authorization": f"Bearer {foreign}"},
        ).status_code
        == 401
    )


def test_jobs_cancel_is_idempotent_and_requires_scope():
    seed_reference_data()
    created = client.post(
        "/api/v1/jobs",
        json={"job_type": "risk", "payload": {}},
        headers=job_headers("jobs:write", "jobs:cancel"),
    )
    job_id = created.json()["id"]

    first = client.post(
        f"/api/v1/jobs/{job_id}/cancel", headers=job_headers("jobs:cancel")
    )
    second = client.post(
        f"/api/v1/jobs/{job_id}/cancel", headers=job_headers("jobs:cancel")
    )
    assert first.status_code == second.status_code == 200
    assert first.json()["status"] == second.json()["status"] == "CANCELLED"

    denied = client.post(
        f"/api/v1/jobs/{job_id}/cancel", headers=job_headers("jobs:read")
    )
    assert denied.status_code == 403


def test_readiness_alias():
    assert client.get("/health/readiness").status_code == 200
