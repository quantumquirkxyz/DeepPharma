"""Bounded, durable local job queue for the ADR-005 deferred extension.

This is a single-host SQLite implementation. It gives every job a durable
identity, an explicit lease, a bounded retry count, terminal failure and
cancellation states, plus one idempotent business effect per
``(scope, job_type, idempotency_key, payload_fingerprint)``. It does not claim
distributed delivery guarantees.
"""

from __future__ import annotations

import json
import sqlite3
import threading
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from enum import StrEnum
from pathlib import Path
from typing import Any
from uuid import uuid4

from .evidence import content_digest


class JobStatus(StrEnum):
    PENDING = "PENDIENTE"
    RUNNING = "EJECUTANDO"
    RETRYING = "REINTENTANDO"
    COMPLETED = "COMPLETADO"
    FAILED = "FALLIDO"
    CANCELLED = "CANCELADO"


TERMINAL_STATUSES = frozenset(
    {JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CANCELLED}
)
CLAIMABLE_STATUSES = frozenset({JobStatus.PENDING, JobStatus.RETRYING})
MAX_ATTEMPTS = 10


class JobError(ValueError):
    """Caller-actionable job error carrying a stable code."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


class JobValidationError(JobError):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(code, message)


class JobConflictError(JobError):
    """Same idempotency key reused with a different payload."""

    def __init__(
        self, message: str = "La Idempotency-Key ya fue usada con otro payload"
    ) -> None:
        super().__init__("IDEMPOTENCY_CONFLICT", message)


class JobNotFoundError(JobError):
    def __init__(self, message: str = "No existe el job solicitado") -> None:
        super().__init__("JOB_NOT_FOUND", message)


class JobStateError(JobError):
    """A state transition is not allowed from the current job state."""


_SCHEMA = (
    """
    CREATE TABLE IF NOT EXISTS jobs (
        job_id TEXT PRIMARY KEY,
        run_id TEXT NOT NULL,
        trace_id TEXT NOT NULL,
        scope TEXT NOT NULL,
        job_type TEXT NOT NULL,
        idempotency_key TEXT NOT NULL,
        payload_fingerprint TEXT NOT NULL,
        payload TEXT NOT NULL,
        payload_keys TEXT NOT NULL,
        status TEXT NOT NULL,
        attempts INTEGER NOT NULL DEFAULT 0,
        max_attempts INTEGER NOT NULL,
        lease_owner TEXT,
        lease_expires_at TEXT,
        last_error TEXT,
        result_digest TEXT,
        effect_id TEXT,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        completed_at TEXT,
        cancelled_at TEXT,
        UNIQUE (scope, job_type, idempotency_key)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS job_effects (
        effect_id TEXT PRIMARY KEY,
        scope TEXT NOT NULL,
        job_type TEXT NOT NULL,
        idempotency_key TEXT NOT NULL,
        payload_fingerprint TEXT NOT NULL,
        job_id TEXT NOT NULL,
        run_id TEXT NOT NULL,
        trace_id TEXT NOT NULL,
        result_digest TEXT NOT NULL,
        created_at TEXT NOT NULL,
        UNIQUE (scope, job_type, idempotency_key)
    )
    """,
    """
    CREATE INDEX IF NOT EXISTS jobs_claimable
        ON jobs (status, created_at)
    """,
)


@dataclass(frozen=True, slots=True)
class JobRecord:
    job_id: str
    run_id: str
    trace_id: str
    scope: str
    job_type: str
    idempotency_key: str
    payload_fingerprint: str
    payload_keys: tuple[str, ...]
    status: JobStatus
    attempts: int
    max_attempts: int
    last_error: str | None
    result_digest: str | None
    effect_id: str | None
    created_at: str
    updated_at: str
    completed_at: str | None
    cancelled_at: str | None

    @property
    def terminal(self) -> bool:
        return self.status in TERMINAL_STATUSES

    def public_view(self) -> dict[str, Any]:
        """Project the job without its payload values.

        Evidence must link job/run/trace identity and never expose the stored
        payload, so only key names and the payload fingerprint are returned.
        """

        return {
            "jobId": self.job_id,
            "runId": self.run_id,
            "traceId": self.trace_id,
            "scope": self.scope,
            "jobType": self.job_type,
            "status": self.status.value,
            "attempts": self.attempts,
            "maxAttempts": self.max_attempts,
            "payloadFingerprint": self.payload_fingerprint,
            "payloadKeys": list(self.payload_keys),
            "lastError": self.last_error,
            "resultDigest": self.result_digest,
            "effectId": self.effect_id,
            "createdAt": self.created_at,
            "updatedAt": self.updated_at,
            "completedAt": self.completed_at,
            "cancelledAt": self.cancelled_at,
        }


@dataclass(frozen=True, slots=True)
class JobEffect:
    effect_id: str
    job_id: str
    run_id: str
    trace_id: str
    result_digest: str
    created_at: str


def _utc_now() -> datetime:
    return datetime.now(UTC)


def _iso(value: datetime) -> str:
    return value.astimezone(UTC).isoformat()


class SQLiteJobStore:
    """Durable job store backed by one SQLite file."""

    def __init__(
        self,
        path: str | Path,
        *,
        lease_seconds: int = 30,
        max_attempts: int = 3,
        clock: Callable[[], datetime] | None = None,
    ) -> None:
        if lease_seconds < 1:
            raise JobValidationError(
                "INVALID_LEASE", "lease_seconds debe ser mayor que cero"
            )
        if not 1 <= max_attempts <= MAX_ATTEMPTS:
            raise JobValidationError(
                "INVALID_MAX_ATTEMPTS", "max_attempts debe estar entre 1 y 10"
            )
        self.path = str(path)
        self.lease_seconds = lease_seconds
        self.max_attempts = max_attempts
        self._clock = clock or _utc_now
        self._lock = threading.Lock()
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        with self._connection() as connection:
            if self.path != ":memory:":
                connection.execute("PRAGMA journal_mode=WAL")
            for statement in _SCHEMA:
                connection.execute(statement)

    # -- infrastructure -------------------------------------------------

    def _now(self) -> datetime:
        return self._clock().astimezone(UTC)

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(
            self.path,
            timeout=5,
            isolation_level=None,
            check_same_thread=False,
        )
        connection.row_factory = sqlite3.Row
        try:
            connection.execute("PRAGMA busy_timeout = 5000")
            yield connection
        finally:
            connection.close()

    @contextmanager
    def _transaction(self) -> Iterator[sqlite3.Connection]:
        with self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            try:
                yield connection
            except BaseException:
                connection.execute("ROLLBACK")
                raise
            else:
                connection.execute("COMMIT")

    @staticmethod
    def _row_to_record(row: sqlite3.Row) -> JobRecord:
        return JobRecord(
            job_id=row["job_id"],
            run_id=row["run_id"],
            trace_id=row["trace_id"],
            scope=row["scope"],
            job_type=row["job_type"],
            idempotency_key=row["idempotency_key"],
            payload_fingerprint=row["payload_fingerprint"],
            payload_keys=tuple(json.loads(row["payload_keys"])),
            status=JobStatus(row["status"]),
            attempts=row["attempts"],
            max_attempts=row["max_attempts"],
            last_error=row["last_error"],
            result_digest=row["result_digest"],
            effect_id=row["effect_id"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
            completed_at=row["completed_at"],
            cancelled_at=row["cancelled_at"],
        )

    @staticmethod
    def _load_row(connection: sqlite3.Connection, job_id: str) -> sqlite3.Row:
        row = connection.execute(
            "SELECT * FROM jobs WHERE job_id = ?", (job_id,)
        ).fetchone()
        if row is None:
            raise JobNotFoundError()
        return row

    # -- submit / read --------------------------------------------------

    def create_job(
        self,
        *,
        scope: str,
        job_type: str,
        idempotency_key: str,
        payload: dict[str, Any],
        max_attempts: int | None = None,
        trace_id: str | None = None,
        run_id: str | None = None,
    ) -> tuple[JobRecord, bool]:
        """Create the job or replay the matching duplicate.

        Returns ``(record, created)``. A duplicate key with a different payload
        fingerprint is rejected with ``JobConflictError``.
        """

        if not scope.strip() or not job_type.strip() or not idempotency_key.strip():
            raise JobValidationError(
                "INVALID_JOB_IDENTITY",
                "scope, job_type e idempotency_key son obligatorios",
            )
        bound_attempts = max_attempts if max_attempts is not None else self.max_attempts
        if not 1 <= bound_attempts <= MAX_ATTEMPTS:
            raise JobValidationError(
                "INVALID_MAX_ATTEMPTS", "max_attempts debe estar entre 1 y 10"
            )
        fingerprint = content_digest(payload)
        keys = sorted(str(key) for key in payload)
        now = _iso(self._now())
        with self._lock, self._transaction() as connection:
            existing = connection.execute(
                "SELECT * FROM jobs WHERE scope = ? AND job_type = ? "
                "AND idempotency_key = ?",
                (scope, job_type, idempotency_key),
            ).fetchone()
            if existing is not None:
                if existing["payload_fingerprint"] != fingerprint:
                    raise JobConflictError()
                return self._row_to_record(existing), False
            job_id = f"job_{uuid4().hex}"
            record = JobRecord(
                job_id=job_id,
                run_id=run_id or f"run_{uuid4().hex}",
                trace_id=trace_id or str(uuid4()),
                scope=scope,
                job_type=job_type,
                idempotency_key=idempotency_key,
                payload_fingerprint=fingerprint,
                payload_keys=tuple(keys),
                status=JobStatus.PENDING,
                attempts=0,
                max_attempts=bound_attempts,
                last_error=None,
                result_digest=None,
                effect_id=None,
                created_at=now,
                updated_at=now,
                completed_at=None,
                cancelled_at=None,
            )
            connection.execute(
                "INSERT INTO jobs (job_id, run_id, trace_id, scope, job_type, "
                "idempotency_key, payload_fingerprint, payload, payload_keys, "
                "status, attempts, max_attempts, created_at, updated_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?, ?, ?)",
                (
                    record.job_id,
                    record.run_id,
                    record.trace_id,
                    record.scope,
                    record.job_type,
                    record.idempotency_key,
                    record.payload_fingerprint,
                    json.dumps(payload, ensure_ascii=True, sort_keys=True),
                    json.dumps(keys),
                    record.status.value,
                    record.max_attempts,
                    record.created_at,
                    record.updated_at,
                ),
            )
            return record, True

    def get(self, job_id: str) -> JobRecord:
        with self._connection() as connection:
            return self._row_to_record(self._load_row(connection, job_id))

    def counts_by_status(self) -> dict[str, int]:
        with self._connection() as connection:
            rows = connection.execute(
                "SELECT status, COUNT(*) AS total FROM jobs GROUP BY status"
            ).fetchall()
        return {row["status"]: row["total"] for row in rows}

    def effect_for(
        self, scope: str, job_type: str, idempotency_key: str
    ) -> JobEffect | None:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT * FROM job_effects WHERE scope = ? AND job_type = ? "
                "AND idempotency_key = ?",
                (scope, job_type, idempotency_key),
            ).fetchone()
        if row is None:
            return None
        return JobEffect(
            effect_id=row["effect_id"],
            job_id=row["job_id"],
            run_id=row["run_id"],
            trace_id=row["trace_id"],
            result_digest=row["result_digest"],
            created_at=row["created_at"],
        )

    # -- state transitions ---------------------------------------------

    def cancel(self, job_id: str) -> JobRecord:
        now = _iso(self._now())
        with self._lock, self._transaction() as connection:
            record = self._row_to_record(self._load_row(connection, job_id))
            if record.status is JobStatus.CANCELLED:
                return record
            if record.status in {JobStatus.COMPLETED, JobStatus.FAILED}:
                raise JobStateError(
                    "JOB_ALREADY_TERMINAL", "El job ya alcanzó un estado terminal"
                )
            if record.status is JobStatus.RUNNING:
                raise JobStateError(
                    "JOB_RUNNING",
                    "El job está en ejecución; la cancelación explícita solo aplica "
                    "a jobs pendientes o en reintento",
                )
            connection.execute(
                "UPDATE jobs SET status = ?, cancelled_at = ?, updated_at = ?, "
                "lease_owner = NULL, lease_expires_at = NULL WHERE job_id = ?",
                (JobStatus.CANCELLED.value, now, now, job_id),
            )
            return self._row_to_record(self._load_row(connection, job_id))

    def claim(
        self, worker_id: str, *, now: datetime | None = None
    ) -> tuple[JobRecord, dict[str, Any]] | None:
        """Lease the oldest claimable job, recovering expired leases first."""

        if not worker_id.strip():
            raise JobValidationError("INVALID_WORKER", "worker_id es obligatorio")
        moment = now or self._now()
        moment_iso = _iso(moment)
        lease_iso = _iso(moment + timedelta(seconds=self.lease_seconds))
        with self._lock, self._transaction() as connection:
            self._recover_expired(connection, moment_iso)
            row = connection.execute(
                "SELECT * FROM jobs WHERE status IN (?, ?) AND attempts < max_attempts "
                "ORDER BY created_at, rowid LIMIT 1",
                (JobStatus.PENDING.value, JobStatus.RETRYING.value),
            ).fetchone()
            if row is None:
                return None
            connection.execute(
                "UPDATE jobs SET status = ?, attempts = attempts + 1, "
                "lease_owner = ?, lease_expires_at = ?, updated_at = ? "
                "WHERE job_id = ?",
                (
                    JobStatus.RUNNING.value,
                    worker_id,
                    lease_iso,
                    moment_iso,
                    row["job_id"],
                ),
            )
            claimed = self._row_to_record(self._load_row(connection, row["job_id"]))
            payload = json.loads(row["payload"])
        return claimed, payload

    def renew_lease(
        self, job_id: str, worker_id: str, *, now: datetime | None = None
    ) -> JobRecord:
        """Extend a live lease so a slow handler is not recovered mid-run."""

        moment = now or self._now()
        moment_iso = _iso(moment)
        lease_iso = _iso(moment + timedelta(seconds=self.lease_seconds))
        with self._lock, self._transaction() as connection:
            record = self._row_to_record(self._load_row(connection, job_id))
            if record.status is not JobStatus.RUNNING:
                raise JobStateError(
                    "JOB_NOT_RUNNING", "Solo un job en ejecución puede renovar su lease"
                )
            self._assert_lease_owner(connection, record, worker_id)
            connection.execute(
                "UPDATE jobs SET lease_expires_at = ?, updated_at = ? WHERE job_id = ?",
                (lease_iso, moment_iso, job_id),
            )
            return self._row_to_record(self._load_row(connection, job_id))

    def complete(
        self, job_id: str, worker_id: str, result: dict[str, Any]
    ) -> JobRecord:
        """Commit exactly one effect and mark the job completed atomically."""

        now = _iso(self._now())
        result_digest = content_digest(result)
        with self._lock, self._transaction() as connection:
            record = self._row_to_record(self._load_row(connection, job_id))
            if record.status is not JobStatus.RUNNING:
                raise JobStateError(
                    "JOB_NOT_RUNNING", "Solo un job en ejecución puede completarse"
                )
            self._assert_lease_owner(connection, record, worker_id)
            effect = connection.execute(
                "SELECT effect_id, result_digest FROM job_effects WHERE scope = ? "
                "AND job_type = ? AND idempotency_key = ?",
                (record.scope, record.job_type, record.idempotency_key),
            ).fetchone()
            if effect is None:
                effect_id = f"fx_{uuid4().hex}"
                connection.execute(
                    "INSERT INTO job_effects (effect_id, scope, job_type, "
                    "idempotency_key, payload_fingerprint, job_id, run_id, trace_id, "
                    "result_digest, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (
                        effect_id,
                        record.scope,
                        record.job_type,
                        record.idempotency_key,
                        record.payload_fingerprint,
                        record.job_id,
                        record.run_id,
                        record.trace_id,
                        result_digest,
                        now,
                    ),
                )
            else:
                effect_id = effect["effect_id"]
                # The committed effect is the audit record; adopt its digest so
                # jobs.result_digest never disagrees with job_effects.result_digest.
                result_digest = effect["result_digest"]
            connection.execute(
                "UPDATE jobs SET status = ?, last_error = NULL, result_digest = ?, "
                "effect_id = ?, lease_owner = NULL, lease_expires_at = NULL, "
                "updated_at = ?, completed_at = ? WHERE job_id = ?",
                (
                    JobStatus.COMPLETED.value,
                    result_digest,
                    effect_id,
                    now,
                    now,
                    job_id,
                ),
            )
            return self._row_to_record(self._load_row(connection, job_id))

    def fail(
        self,
        job_id: str,
        worker_id: str,
        error_code: str,
        *,
        transient: bool,
    ) -> JobRecord:
        """Record a failed attempt; retry only while the bound allows it."""

        now = _iso(self._now())
        with self._lock, self._transaction() as connection:
            record = self._row_to_record(self._load_row(connection, job_id))
            if record.status is not JobStatus.RUNNING:
                raise JobStateError(
                    "JOB_NOT_RUNNING", "Solo un job en ejecución puede fallar"
                )
            self._assert_lease_owner(connection, record, worker_id)
            terminal = not transient or record.attempts >= record.max_attempts
            connection.execute(
                "UPDATE jobs SET status = ?, last_error = ?, lease_owner = NULL, "
                "lease_expires_at = NULL, updated_at = ?, completed_at = ? "
                "WHERE job_id = ?",
                (
                    JobStatus.FAILED.value if terminal else JobStatus.RETRYING.value,
                    error_code,
                    now,
                    now if terminal else None,
                    job_id,
                ),
            )
            return self._row_to_record(self._load_row(connection, job_id))

    def recover_expired(self, *, now: datetime | None = None) -> int:
        """Requeue or terminally fail jobs whose lease expired."""

        moment_iso = _iso(now or self._now())
        with self._lock, self._transaction() as connection:
            return self._recover_expired(connection, moment_iso)

    # -- internals ------------------------------------------------------

    @staticmethod
    def _assert_lease_owner(
        connection: sqlite3.Connection, record: JobRecord, worker_id: str
    ) -> None:
        row = connection.execute(
            "SELECT lease_owner FROM jobs WHERE job_id = ?", (record.job_id,)
        ).fetchone()
        if row is None or row["lease_owner"] != worker_id:
            raise JobStateError(
                "LEASE_OWNER_MISMATCH", "El lease pertenece a otro worker"
            )

    def _recover_expired(self, connection: sqlite3.Connection, moment_iso: str) -> int:
        rows = connection.execute(
            "SELECT * FROM jobs WHERE status = ? AND lease_expires_at IS NOT NULL "
            "AND lease_expires_at <= ?",
            (JobStatus.RUNNING.value, moment_iso),
        ).fetchall()
        for row in rows:
            attempts = row["attempts"]
            terminal = attempts >= row["max_attempts"]
            connection.execute(
                "UPDATE jobs SET status = ?, last_error = ?, lease_owner = NULL, "
                "lease_expires_at = NULL, updated_at = ?, completed_at = ? "
                "WHERE job_id = ?",
                (
                    JobStatus.FAILED.value if terminal else JobStatus.RETRYING.value,
                    "LEASE_EXPIRED",
                    moment_iso,
                    moment_iso if terminal else None,
                    row["job_id"],
                ),
            )
        return len(rows)


__all__ = [
    "TERMINAL_STATUSES",
    "JobConflictError",
    "JobEffect",
    "JobError",
    "JobNotFoundError",
    "JobRecord",
    "JobStateError",
    "JobStatus",
    "JobValidationError",
    "SQLiteJobStore",
]
