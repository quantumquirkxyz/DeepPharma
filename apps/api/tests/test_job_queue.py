import asyncio
import time

import pytest

from app.job_queue import IdempotencyConflict, JobStatus, LocalJobWorker, SQLiteJobStore
from app.worker import build_job_handlers


def test_enqueue_is_durable_and_idempotent(tmp_path):
    path = tmp_path / "jobs.sqlite"
    store = SQLiteJobStore(path)
    first = store.enqueue("risk", {"item": 1}, idempotency_key="risk-1")
    assert store.enqueue("risk", {"item": 1}, idempotency_key="risk-1").id == first.id
    with pytest.raises(IdempotencyConflict):
        store.enqueue("risk", {"item": 2}, idempotency_key="risk-1")
    store.close()

    reopened = SQLiteJobStore(path)
    assert reopened.get(first.id).status is JobStatus.PENDING
    reopened.close()


def test_registered_noop_job_succeeds_with_store():
    store = SQLiteJobStore()
    job = store.enqueue("noop", {"value": "safe"}, idempotency_key="noop-1")

    result = LocalJobWorker(store, build_job_handlers()).run_once()

    assert result.status is JobStatus.SUCCEEDED
    assert result.result == {"status": "ok", "value": "safe"}
    assert store.get(job.id).attempts == 1


def test_registered_job_rejects_invalid_payload_and_retries():
    store = SQLiteJobStore()
    job = store.enqueue("health_check", {"unexpected": True}, max_attempts=2)
    worker = LocalJobWorker(store, build_job_handlers())

    first = worker.run_once()
    assert first.status is JobStatus.PENDING
    assert first.last_error == "JobPayloadError: health_check payload must be empty"

    store._connection.execute("UPDATE jobs SET run_at = 0 WHERE id = ?", (job.id,))
    store._connection.commit()
    second = worker.run_once()
    assert second.status is JobStatus.FAILED
    assert second.attempts == 2


def test_worker_succeeds_and_records_result():
    store = SQLiteJobStore()
    job = store.enqueue("sum", {"a": 2, "b": 3})
    result = LocalJobWorker(
        store, {"sum": lambda payload: payload["a"] + payload["b"]}
    ).run_once()
    assert result.status is JobStatus.SUCCEEDED
    assert result.result == 5
    assert store.get(job.id).attempts == 1


def test_worker_retries_then_fails_after_attempt_budget():
    store = SQLiteJobStore()
    job = store.enqueue("bad", {}, max_attempts=2)
    worker = LocalJobWorker(
        store, {"bad": lambda _: (_ for _ in ()).throw(RuntimeError("broken"))}
    )

    first = worker.run_once()
    assert first.status is JobStatus.PENDING
    assert first.attempts == 1
    assert first.last_error == "RuntimeError: broken"
    assert first.run_at > time.time()

    # Simulate the scheduler reaching the exponential backoff deadline.
    store._connection.execute("UPDATE jobs SET run_at = 0 WHERE id = ?", (job.id,))
    store._connection.commit()
    second = worker.run_once()
    assert second.status is JobStatus.FAILED
    assert second.attempts == 2


def test_timeout_is_a_retryable_failure():
    store = SQLiteJobStore()
    job = store.enqueue("slow", {}, max_attempts=1)
    worker = LocalJobWorker(
        store, {"slow": lambda _: time.sleep(0.05)}, timeout_seconds=0.001
    )
    result = worker.run_once()
    assert result.status is JobStatus.FAILED
    assert result.last_error == "job timed out"
    assert store.get(job.id).attempts == 1


def test_pending_job_can_be_cancelled_without_running():
    store = SQLiteJobStore()
    job = store.enqueue("never", {})
    assert store.cancel(job.id).status is JobStatus.CANCELLED
    assert LocalJobWorker(store, {"never": lambda _: None}).run_once() is None


def test_running_job_cancellation_is_durable():
    async def scenario():
        store = SQLiteJobStore()
        started = asyncio.Event()
        release = asyncio.Event()

        async def handler(_):
            started.set()
            await release.wait()

        job = store.enqueue("wait", {})
        worker = LocalJobWorker(store, {"wait": handler})
        task = asyncio.create_task(worker.run_once_async())
        await started.wait()
        worker.cancel(job.id)
        with pytest.raises(asyncio.CancelledError):
            await task
        assert store.get(job.id).status is JobStatus.CANCELLED

    asyncio.run(scenario())


def test_expired_lease_is_reclaimed():
    store = SQLiteJobStore()
    job = store.enqueue("work", {})
    claimed = store.claim(lease_seconds=0.001)
    assert claimed.id == job.id
    time.sleep(0.01)
    assert store.reclaim_expired() == 1
    assert store.get(job.id).status is JobStatus.PENDING
