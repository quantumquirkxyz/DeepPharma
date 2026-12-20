"""Focused fixtures for the durable local job queue (issue #67)."""

from __future__ import annotations

import json
import sqlite3
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from app.job_queue import (
    JobConflictError,
    JobStateError,
    JobStatus,
    JobValidationError,
    SQLiteJobStore,
)
from app.worker import (
    JOB_TYPE_REQUIRED_FIELDS,
    JobHandlerError,
    LocalJobWorker,
    build_job_handlers,
    validate_job_payload,
)


def flaky_handler(payload, context):
    fail_until = payload.get("fail_until_attempt", 0)
    if context.attempt <= fail_until:
        raise JobHandlerError("TRANSIENT_FAILURE", transient=True)
    return {"attempt": context.attempt}


def invalid_handler(payload, context):
    raise JobHandlerError("PERMANENT_FAILURE", transient=False)


FLAKY_HANDLERS = {"sample.flaky": flaky_handler}
INVALID_HANDLERS = {"sample.invalid": invalid_handler}


class FakeClock:
    def __init__(self) -> None:
        self.now = datetime(2026, 12, 8, 12, 0, tzinfo=UTC)

    def __call__(self) -> datetime:
        return self.now

    def advance(self, seconds: int) -> None:
        self.now += timedelta(seconds=seconds)


@pytest.fixture
def clock() -> FakeClock:
    return FakeClock()


@pytest.fixture
def store(tmp_path, clock: FakeClock) -> SQLiteJobStore:
    return SQLiteJobStore(
        tmp_path / "jobs.db",
        lease_seconds=30,
        max_attempts=3,
        clock=clock,
    )


def submit(store: SQLiteJobStore, key: str = "job-key-1", **overrides):
    payload = overrides.pop("payload", {"note": "synthetic"})
    return store.create_job(
        scope=overrides.pop("scope", "center:1"),
        job_type=overrides.pop("job_type", "sample.echo"),
        idempotency_key=key,
        payload=payload,
        trace_id=overrides.pop("trace_id", "trace-queue-1"),
        **overrides,
    )


def test_success_persists_completed_state_and_one_effect(store) -> None:
    record, created = submit(store)

    processed = LocalJobWorker(store, worker_id="worker-a").drain()

    assert created is True
    assert [job.status for job in processed] == [JobStatus.COMPLETED]
    final = store.get(record.job_id)
    assert (final.status, final.attempts, final.last_error) == (
        JobStatus.COMPLETED,
        1,
        None,
    )
    assert final.effect_id and final.result_digest
    effect = store.effect_for("center:1", "sample.echo", "job-key-1")
    assert effect is not None
    assert (effect.job_id, effect.run_id, effect.trace_id) == (
        final.job_id,
        final.run_id,
        "trace-queue-1",
    )
    assert store.counts_by_status() == {JobStatus.COMPLETED.value: 1}


def test_duplicate_key_with_same_payload_is_one_job(store) -> None:
    first, first_created = submit(store)
    second, second_created = submit(store)

    assert first_created is True
    assert second_created is False
    assert first.job_id == second.job_id
    assert store.counts_by_status() == {JobStatus.PENDING.value: 1}

    LocalJobWorker(store).drain()
    assert store.effect_for("center:1", "sample.echo", "job-key-1") is not None


def test_subprocess_duplicate_submission_commits_one_effect(tmp_path) -> None:
    """Separate processes must serialize the idempotent create/claim path."""

    database = tmp_path / "jobs.db"
    gate = tmp_path / "start"
    ready_dir = tmp_path / "ready"
    ready_dir.mkdir()
    SQLiteJobStore(database)
    worker_count = 8
    script = """
import json
import sys
import time
from pathlib import Path

from app.job_queue import SQLiteJobStore

database, gate, ready, worker_id = sys.argv[1:]
Path(ready).touch()
while not Path(gate).exists():
    time.sleep(0.005)
store = SQLiteJobStore(database)
record, created = store.create_job(
    scope="center:concurrent",
    job_type="sample.echo",
    idempotency_key="same-key",
    payload={"note": "synthetic"},
)
claimed = store.claim(worker_id)
completed = False
if claimed is not None:
    store.complete(claimed[0].job_id, worker_id, {"ok": True})
    completed = True
print(json.dumps({"created": created, "job_id": record.job_id, "completed": completed}))
"""
    processes: list[subprocess.Popen[str]] = []
    try:
        for index in range(worker_count):
            processes.append(
                subprocess.Popen(
                    [
                        sys.executable,
                        "-c",
                        script,
                        str(database),
                        str(gate),
                        str(ready_dir / f"{index}.ready"),
                        f"process-{index}",
                    ],
                    cwd=Path(__file__).parents[1],
                    text=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )
            )

        deadline = time.monotonic() + 10
        while len(list(ready_dir.glob("*.ready"))) != worker_count:
            if time.monotonic() >= deadline:
                raise AssertionError("subprocess workers did not become ready")
            time.sleep(0.01)
        gate.touch()
        results = []
        for process in processes:
            stdout, stderr = process.communicate(timeout=10)
            assert process.returncode == 0, stderr
            results.append(json.loads(stdout))
    finally:
        gate.touch()
        for process in processes:
            if process.poll() is None:
                process.kill()
                process.wait()

    assert sum(result["created"] for result in results) == 1
    assert len({result["job_id"] for result in results}) == 1
    assert sum(result["completed"] for result in results) == 1
    assert SQLiteJobStore(database).counts_by_status() == {JobStatus.COMPLETED.value: 1}
    assert (
        SQLiteJobStore(database).effect_for(
            "center:concurrent", "sample.echo", "same-key"
        )
        is not None
    )


def test_threads_claim_each_job_once(tmp_path) -> None:
    """Concurrent claimers must never lease the same pending job twice."""

    database = tmp_path / "jobs.db"
    seed = SQLiteJobStore(database)
    job_count = 24
    for index in range(job_count):
        seed.create_job(
            scope="center:concurrent",
            job_type="sample.echo",
            idempotency_key=f"key-{index}",
            payload={"index": index},
        )

    barrier = threading.Barrier(job_count)

    def claim(index: int) -> str:
        store = SQLiteJobStore(database)
        barrier.wait(timeout=10)
        claimed = store.claim(f"thread-{index}")
        assert claimed is not None
        return claimed[0].job_id

    with ThreadPoolExecutor(max_workers=job_count) as executor:
        claimed_ids = list(executor.map(claim, range(job_count)))

    assert len(claimed_ids) == job_count
    assert len(set(claimed_ids)) == job_count
    assert seed.counts_by_status() == {JobStatus.RUNNING.value: job_count}


def test_duplicate_key_with_conflicting_payload_is_rejected(store) -> None:
    submit(store)

    with pytest.raises(JobConflictError) as error:
        submit(store, payload={"note": "different"})

    assert error.value.code == "IDEMPOTENCY_CONFLICT"


def test_transient_failure_retries_within_bound_and_records_attempts(store) -> None:
    record, _ = submit(
        store,
        key="flaky-key",
        job_type="sample.flaky",
        payload={"fail_until_attempt": 99},
        max_attempts=2,
    )
    worker = LocalJobWorker(store, FLAKY_HANDLERS, worker_id="worker-a")

    first = worker.process_once()
    second = worker.process_once()

    assert (first.status, first.attempts, first.last_error) == (
        JobStatus.RETRYING,
        1,
        "TRANSIENT_FAILURE",
    )
    assert (second.status, second.attempts, second.last_error) == (
        JobStatus.FAILED,
        2,
        "TRANSIENT_FAILURE",
    )
    assert store.get(record.job_id).attempts == 2
    assert worker.process_once() is None
    assert store.effect_for("center:1", "sample.flaky", "flaky-key") is None


def test_transient_failure_succeeds_after_retry(store) -> None:
    submit(
        store,
        key="recovers-key",
        job_type="sample.flaky",
        payload={"fail_until_attempt": 1},
        max_attempts=3,
    )

    processed = LocalJobWorker(store, FLAKY_HANDLERS).drain()

    assert [job.status for job in processed] == [
        JobStatus.RETRYING,
        JobStatus.COMPLETED,
    ]
    assert processed[-1].attempts == 2


def test_permanent_failure_is_terminal_after_one_attempt(store) -> None:
    submit(store, key="invalid-key", job_type="sample.invalid")

    processed = LocalJobWorker(store, INVALID_HANDLERS).drain()

    assert len(processed) == 1
    assert (processed[0].status, processed[0].attempts, processed[0].last_error) == (
        JobStatus.FAILED,
        1,
        "PERMANENT_FAILURE",
    )


def test_expired_lease_recovers_and_does_not_duplicate_effect(
    store, clock: FakeClock
) -> None:
    record, _ = submit(store, key="lease-key")
    claimed = store.claim("worker-a")
    assert claimed is not None
    assert claimed[0].status is JobStatus.RUNNING

    clock.advance(31)
    recovered = LocalJobWorker(store, worker_id="worker-b").drain()

    assert [job.status for job in recovered] == [JobStatus.COMPLETED]
    assert recovered[0].job_id == record.job_id
    assert recovered[0].attempts == 2
    assert store.counts_by_status() == {JobStatus.COMPLETED.value: 1}


def test_committed_effect_skips_handler_on_recovery(store, clock: FakeClock) -> None:
    record, _ = submit(store, key="effect-guard-key")
    claimed = store.claim("worker-a")
    assert claimed is not None
    connection = sqlite3.connect(store.path)
    connection.execute(
        "INSERT INTO job_effects (effect_id, scope, job_type, idempotency_key, "
        "payload_fingerprint, job_id, run_id, trace_id, result_digest, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (
            "fx_injected",
            record.scope,
            record.job_type,
            record.idempotency_key,
            record.payload_fingerprint,
            record.job_id,
            record.run_id,
            record.trace_id,
            "injected-digest",
            record.created_at,
        ),
    )
    connection.commit()
    connection.close()
    calls: list[str] = []

    def handler(payload, context):
        calls.append(context.job_id)
        return {"unexpected": True}

    clock.advance(31)
    processed = LocalJobWorker(
        store, {"sample.echo": handler}, worker_id="worker-b"
    ).drain()

    assert calls == []
    assert [job.status for job in processed] == [JobStatus.COMPLETED]
    assert processed[0].effect_id == "fx_injected"


def test_cancel_is_explicit_and_terminal(store) -> None:
    record, _ = submit(store, key="cancel-key")

    cancelled = store.cancel(record.job_id)

    assert cancelled.status is JobStatus.CANCELLED
    assert cancelled.cancelled_at is not None
    assert store.cancel(record.job_id).status is JobStatus.CANCELLED
    assert LocalJobWorker(store).process_once() is None
    assert store.effect_for("center:1", "sample.echo", "cancel-key") is None


def test_cancel_rejects_completed_and_running_jobs(store) -> None:
    record, _ = submit(store, key="cancel-completed")
    LocalJobWorker(store).drain()
    with pytest.raises(JobStateError) as error:
        store.cancel(record.job_id)
    assert error.value.code == "JOB_ALREADY_TERMINAL"

    running, _ = submit(store, key="cancel-running")
    store.claim("worker-a")
    with pytest.raises(JobStateError) as running_error:
        store.cancel(running.job_id)
    assert running_error.value.code == "JOB_RUNNING"


@pytest.mark.parametrize(
    ("job_type", "payload", "code"),
    (
        ("unknown.type", {}, "UNKNOWN_JOB_TYPE"),
        ("sample.echo", [], "INVALID_PAYLOAD"),
        ("sample.echo", {"patient_id": "p-1"}, "RESTRICTED_FIELD"),
        (
            "sample.echo",
            {"nested": [{"email": "nobody@example.test"}]},
            "RESTRICTED_FIELD",
        ),
        ("sample.flaky", {}, "UNKNOWN_JOB_TYPE"),
        ("sample.echo", {"blob": "x" * 70_000}, "PAYLOAD_TOO_LARGE"),
    ),
)
def test_validate_job_payload_rejects_malformed_input(job_type, payload, code) -> None:
    with pytest.raises(JobValidationError) as error:
        validate_job_payload(job_type, payload)
    assert error.value.code == code


def test_public_view_never_exposes_payload_values(store) -> None:
    record, _ = submit(store, payload={"note": "sensitive-placeholder", "count": 2})

    view = record.public_view()

    assert view["payloadKeys"] == ["count", "note"]
    assert "sensitive-placeholder" not in str(view)
    assert view["payloadFingerprint"] == record.payload_fingerprint
    assert set(view) >= {"jobId", "runId", "traceId", "scope", "status", "effectId"}


def test_registered_handlers_cover_the_validation_registry() -> None:
    assert set(build_job_handlers()) == set(JOB_TYPE_REQUIRED_FIELDS) == {"sample.echo"}


def test_failure_injection_job_types_are_not_public() -> None:
    for job_type in ("sample.flaky", "sample.invalid"):
        with pytest.raises(JobValidationError) as error:
            validate_job_payload(job_type, {})
        assert error.value.code == "UNKNOWN_JOB_TYPE"


def test_renew_lease_keeps_a_live_worker_from_being_recovered(store, clock) -> None:
    record, _ = submit(store, key="renew-key")
    store.claim("worker-a")

    clock.advance(20)
    renewed = store.renew_lease(record.job_id, "worker-a", now=clock.now)
    clock.advance(20)

    assert renewed.status is JobStatus.RUNNING
    assert store.recover_expired(now=clock.now) == 0
    assert store.claim("worker-b") is None


def test_lost_lease_completion_does_not_crash_the_worker(store) -> None:
    submit(store, key="lost-lease-key")

    class LostLeaseStore:
        def __init__(self, inner):
            self.inner = inner

        def claim(self, *args, **kwargs):
            return self.inner.claim(*args, **kwargs)

        def effect_for(self, *args, **kwargs):
            return None

        def complete(self, *args, **kwargs):
            raise JobStateError("LEASE_OWNER_MISMATCH", "lost lease")

        def fail(self, *args, **kwargs):
            raise AssertionError("unexpected fail")

    worker = LocalJobWorker(
        LostLeaseStore(store),
        {"sample.echo": lambda payload, context: {"ok": True}},
        worker_id="worker-a",
    )

    assert worker.process_once() is None


def test_renew_after_lost_lease_stops_the_worker_without_crashing(store) -> None:
    submit(store, key="renew-lost-key")

    class StolenLeaseStore:
        def __init__(self, inner):
            self.inner = inner

        def claim(self, *args, **kwargs):
            return self.inner.claim(*args, **kwargs)

        def effect_for(self, *args, **kwargs):
            return None

        def renew_lease(self, *args, **kwargs):
            raise JobStateError("LEASE_OWNER_MISMATCH", "lease stolen")

        def complete(self, *args, **kwargs):
            raise AssertionError("unexpected complete")

        def fail(self, *args, **kwargs):
            raise AssertionError("unexpected fail")

    def handler(payload, context):
        context.renew()
        return {}

    worker = LocalJobWorker(
        StolenLeaseStore(store), {"sample.echo": handler}, worker_id="worker-a"
    )

    assert worker.process_once() is None


def test_recovery_preserves_the_committed_effect_digest(store, clock) -> None:
    record, _ = submit(store, key="digest-key")
    store.claim("worker-a")
    connection = sqlite3.connect(store.path)
    connection.execute(
        "INSERT INTO job_effects (effect_id, scope, job_type, idempotency_key, "
        "payload_fingerprint, job_id, run_id, trace_id, result_digest, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (
            "fx_digest",
            record.scope,
            record.job_type,
            record.idempotency_key,
            record.payload_fingerprint,
            record.job_id,
            record.run_id,
            record.trace_id,
            "committed-effect-digest",
            record.created_at,
        ),
    )
    connection.commit()
    connection.close()
    clock.advance(31)

    processed = LocalJobWorker(store, worker_id="worker-b").drain()

    effect = store.effect_for("center:1", "sample.echo", "digest-key")
    assert processed[0].result_digest == effect.result_digest
    assert store.get(record.job_id).result_digest == "committed-effect-digest"
