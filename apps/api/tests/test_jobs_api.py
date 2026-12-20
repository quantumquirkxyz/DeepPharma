"""API and worker fixtures for the durable jobs seam (issue #67)."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

os.environ.setdefault("SECRET_KEY", "test-only-key-with-at-least-32-bytes")

from fastapi.testclient import TestClient
from test_health import auth_headers, seed_reference_data

from app.job_queue import SQLiteJobStore
from app.jobs_api import _resolve_job_database_path, get_job_store, reset_job_store
from app.main import app
from app.worker import LocalJobWorker


@pytest.fixture
def api(tmp_path):
    seed_reference_data()
    store = SQLiteJobStore(tmp_path / "jobs.db", lease_seconds=30, max_attempts=2)
    app.dependency_overrides[get_job_store] = lambda: store
    try:
        yield TestClient(app), store
    finally:
        app.dependency_overrides.pop(get_job_store, None)


def submit_payload(**overrides):
    body = {
        "scope": "center:1",
        "job_type": "sample.echo",
        "payload": {"note": "synthetic", "count": 2},
    }
    body.update(overrides)
    return body


def post_job(client: TestClient, key: str = "api-key-1", **overrides):
    return client.post(
        "/api/v1/jobs",
        json=submit_payload(**overrides),
        headers={**auth_headers(), "Idempotency-Key": key},
    )


def test_duplicate_submission_returns_same_durable_job(api) -> None:
    client, store = api

    first = post_job(client, key="api-key-1")
    second = post_job(client, key="api-key-1")

    assert first.status_code == 202
    assert second.status_code == 200
    assert first.json()["jobId"] == second.json()["jobId"]
    assert first.json()["status"] == "PENDIENTE"
    assert first.json()["payloadKeys"] == ["count", "note"]
    assert "synthetic" not in first.text
    assert store.counts_by_status() == {"PENDIENTE": 1}


def test_conflicting_payload_for_same_key_is_rejected(api) -> None:
    client, _ = api
    post_job(client, key="conflict-key")

    conflict = post_job(client, key="conflict-key", payload={"note": "changed"})

    assert conflict.status_code == 409
    assert conflict.json()["code"] == "CONFLICT"


def test_submit_requires_idempotency_key(api) -> None:
    client, _ = api

    response = client.post(
        "/api/v1/jobs", json=submit_payload(), headers=auth_headers()
    )

    assert response.status_code == 422


@pytest.mark.parametrize("scope", ("center:2", "global", "center:abc"))
def test_submit_denies_unauthorized_or_malformed_scope(api, scope: str) -> None:
    client, _ = api

    response = post_job(client, key=f"scope-{scope}", scope=scope)

    assert response.status_code in {403, 422}


@pytest.mark.parametrize(
    ("job_type", "payload"),
    (
        ("unknown.type", {}),
        ("sample.echo", {"patient_id": "restricted"}),
        ("sample.flaky", {}),
    ),
)
def test_submit_rejects_malformed_payload(api, job_type: str, payload: dict) -> None:
    client, _ = api

    response = post_job(
        client, key=f"bad-{job_type}", job_type=job_type, payload=payload
    )

    assert response.status_code == 422


def test_job_status_links_job_run_and_trace_without_payload(api) -> None:
    client, store = api
    created = client.post(
        "/api/v1/jobs",
        json=submit_payload(),
        headers={
            **auth_headers(),
            "Idempotency-Key": "linked-key",
            "X-Trace-Id": "trace-api-1",
        },
    )
    assert created.status_code == 202
    job_id = created.json()["jobId"]

    processed = LocalJobWorker(store, worker_id="worker-api").drain()

    assert [job.status.value for job in processed] == ["COMPLETADO"]
    response = client.get(f"/api/v1/jobs/{job_id}", headers=auth_headers())
    assert response.status_code == 200
    body = response.json()
    assert (body["runId"], body["traceId"], body["effectId"]) == (
        created.json()["runId"],
        "trace-api-1",
        processed[0].effect_id,
    )
    assert body["status"] == "COMPLETADO"
    assert body["resultDigest"]
    assert "synthetic" not in response.text
    effect = store.effect_for("center:1", "sample.echo", "linked-key")
    assert effect is not None
    assert effect.job_id == job_id


def test_job_trace_matches_the_request_trace_without_a_header(api) -> None:
    client, _ = api

    created = post_job(client, key="trace-default-key")

    assert created.status_code == 202
    assert created.json()["traceId"] == created.headers["X-Trace-Id"]


def test_job_status_denies_another_center_and_unknown_id(api) -> None:
    client, store = api
    other, _ = store.create_job(
        scope="center:2",
        job_type="sample.echo",
        idempotency_key="other-center",
        payload={},
    )

    denied = client.get(f"/api/v1/jobs/{other.job_id}", headers=auth_headers())
    missing = client.get("/api/v1/jobs/job_missing", headers=auth_headers())

    assert denied.status_code == 403
    assert missing.status_code == 404


def test_cancel_is_explicit(api) -> None:
    client, _ = api
    created = post_job(client, key="cancel-api-key")
    job_id = created.json()["jobId"]

    cancelled = client.post(f"/api/v1/jobs/{job_id}/cancel", headers=auth_headers())
    repeated = client.post(f"/api/v1/jobs/{job_id}/cancel", headers=auth_headers())

    assert cancelled.status_code == 200
    assert cancelled.json()["status"] == "CANCELADO"
    assert cancelled.json()["cancelledAt"]
    assert repeated.status_code == 200
    assert repeated.json()["status"] == "CANCELADO"


def test_cancel_rejects_completed_job(api) -> None:
    client, store = api
    created = post_job(client, key="cancel-completed-api")
    LocalJobWorker(store).drain()

    response = client.post(
        f"/api/v1/jobs/{created.json()['jobId']}/cancel", headers=auth_headers()
    )

    assert response.status_code == 409


def test_jobs_require_authentication(api) -> None:
    client, _ = api

    response = client.post(
        "/api/v1/jobs",
        json=submit_payload(),
        headers={"Idempotency-Key": "anonymous"},
    )

    assert response.status_code == 401


def test_sqlite_store_survives_a_new_connection(tmp_path) -> None:
    path = tmp_path / "durable.db"
    first = SQLiteJobStore(path)
    record, _ = first.create_job(
        scope="center:1",
        job_type="sample.echo",
        idempotency_key="durable-key",
        payload={"note": "durable"},
    )
    LocalJobWorker(first).drain()

    reopened = SQLiteJobStore(path)
    persisted = reopened.get(record.job_id)

    assert persisted.status.value == "COMPLETADO"
    assert persisted.effect_id
    assert reopened.effect_for("center:1", "sample.echo", "durable-key") is not None


def test_job_database_relative_path_is_absolute_and_api_rooted() -> None:
    resolved = _resolve_job_database_path("./runtime/jobs.db")

    assert resolved == str(
        (Path(__file__).parents[1] / "runtime" / "jobs.db").resolve()
    )
    assert Path(resolved).is_absolute()


def test_job_database_absolute_path_is_preserved(tmp_path) -> None:
    configured = str(tmp_path / "explicit" / "jobs.db")

    assert _resolve_job_database_path(configured) == configured


def test_job_database_memory_path_is_preserved() -> None:
    assert _resolve_job_database_path(":memory:") == ":memory:"


def test_job_database_configured_path_creates_missing_parents(
    monkeypatch, tmp_path
) -> None:
    monkeypatch.setenv("JOB_DATABASE_PATH", str(tmp_path / "nested" / "jobs.db"))
    reset_job_store()
    try:
        store = get_job_store()
        assert Path(store.path) == tmp_path / "nested" / "jobs.db"
        assert Path(store.path).exists()
    finally:
        reset_job_store()
