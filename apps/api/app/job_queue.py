"""A small durable local job queue.

The module intentionally has no dependency on API models or migrations. The
SQLite store is an integration seam: callers can provide another JobStore.
"""

from __future__ import annotations

import asyncio
import inspect
import json
import sqlite3
import threading
import time
import uuid
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Any, Protocol


class JobStatus(StrEnum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    SUCCEEDED = "SUCCEEDED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class IdempotencyConflict(ValueError):
    """Raised when a key is reused for a different job payload."""


@dataclass(frozen=True, slots=True)
class Job:
    id: str
    job_type: str
    payload: dict[str, Any]
    status: JobStatus
    attempts: int
    max_attempts: int
    run_at: float
    idempotency_key: str | None
    lease_token: str | None
    lease_expires_at: float | None
    cancellation_requested: bool
    result: Any
    last_error: str | None
    created_at: float
    updated_at: float
    owner_id: int | None = None
    owner_scope: str | None = None


class JobStore(Protocol):
    """Persistence port used by the worker."""

    def enqueue(
        self,
        job_type: str,
        payload: dict[str, Any],
        *,
        idempotency_key: str | None = None,
        max_attempts: int = 3,
        run_at: float | None = None,
        owner_id: int | None = None,
        owner_scope: str | None = None,
    ) -> Job: ...
    def get(self, job_id: str) -> Job | None: ...
    def claim(self, *, lease_seconds: float) -> Job | None: ...
    def succeed(self, job_id: str, lease_token: str, result: Any = None) -> Job: ...
    def fail(self, job_id: str, lease_token: str, error: str) -> Job: ...
    def cancel(self, job_id: str) -> Job | None: ...
    def cancel_claim(self, job_id: str, lease_token: str) -> Job: ...
    def reclaim_expired(self) -> int: ...


class SQLiteJobStore:
    """SQLite-backed store safe for multiple local worker processes."""

    def __init__(self, path: str | Path = ":memory:") -> None:
        self.path = str(path)
        self._lock = threading.RLock()
        self._connection = sqlite3.connect(self.path, check_same_thread=False)
        self._connection.row_factory = sqlite3.Row
        self._connection.execute("PRAGMA busy_timeout = 5000")
        self._connection.execute("PRAGMA journal_mode = WAL")
        self._connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS jobs (
                id TEXT PRIMARY KEY, job_type TEXT NOT NULL, payload TEXT NOT NULL,
                status TEXT NOT NULL, attempts INTEGER NOT NULL DEFAULT 0,
                max_attempts INTEGER NOT NULL, run_at REAL NOT NULL,
                idempotency_key TEXT UNIQUE, lease_token TEXT, lease_expires_at REAL,
                cancellation_requested INTEGER NOT NULL DEFAULT 0, result TEXT,
                owner_id INTEGER, owner_scope TEXT,
                last_error TEXT, created_at REAL NOT NULL, updated_at REAL NOT NULL
            );
            CREATE INDEX IF NOT EXISTS jobs_claim_idx
                ON jobs(status, run_at, lease_expires_at);
            """
        )
        columns = {
            row[1] for row in self._connection.execute("PRAGMA table_info(jobs)")
        }
        if "owner_id" not in columns:
            self._connection.execute("ALTER TABLE jobs ADD COLUMN owner_id INTEGER")
        if "owner_scope" not in columns:
            self._connection.execute("ALTER TABLE jobs ADD COLUMN owner_scope TEXT")
        self._connection.commit()

    def close(self) -> None:
        with self._lock:
            self._connection.close()

    def enqueue(
        self,
        job_type: str,
        payload: dict[str, Any],
        *,
        idempotency_key: str | None = None,
        max_attempts: int = 3,
        run_at: float | None = None,
        owner_id: int | None = None,
        owner_scope: str | None = None,
    ) -> Job:
        if not job_type:
            raise ValueError("job_type is required")
        if max_attempts < 1:
            raise ValueError("max_attempts must be positive")
        now = time.time()
        with self._lock:
            if idempotency_key is not None:
                existing = self._find_key(idempotency_key)
                if existing:
                    if not self._same_enqueue_request(
                        existing,
                        job_type,
                        payload,
                        max_attempts,
                        run_at,
                        owner_id,
                        owner_scope,
                    ):
                        raise IdempotencyConflict(idempotency_key)
                    return existing
            job_id = str(uuid.uuid4())
            try:
                self._connection.execute(
                    """INSERT INTO jobs
                    (id, job_type, payload, status, max_attempts, run_at, idempotency_key, owner_id, owner_scope, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        job_id,
                        job_type,
                        json.dumps(payload, sort_keys=True),
                        JobStatus.PENDING.value,
                        max_attempts,
                        run_at if run_at is not None else now,
                        idempotency_key,
                        owner_id,
                        owner_scope,
                        now,
                        now,
                    ),
                )
            except sqlite3.IntegrityError:
                existing = (
                    self._find_key(idempotency_key)
                    if idempotency_key is not None
                    else None
                )
                if existing is None:
                    raise
                if not self._same_enqueue_request(
                    existing,
                    job_type,
                    payload,
                    max_attempts,
                    run_at,
                    owner_id,
                    owner_scope,
                ):
                    raise IdempotencyConflict(idempotency_key)
                return existing
            self._connection.commit()
            return self.get(job_id)  # type: ignore[return-value]

    def get(self, job_id: str) -> Job | None:
        with self._lock:
            row = self._connection.execute(
                "SELECT * FROM jobs WHERE id = ?", (job_id,)
            ).fetchone()
            return self._row(row) if row else None

    def claim(self, *, lease_seconds: float) -> Job | None:
        if lease_seconds <= 0:
            raise ValueError("lease_seconds must be positive")
        now = time.time()
        token = str(uuid.uuid4())
        with self._lock:
            self._connection.execute("BEGIN IMMEDIATE")
            row = self._connection.execute(
                """SELECT * FROM jobs WHERE (status = ? AND run_at <= ?)
                   OR (status = ? AND lease_expires_at <= ?)
                   ORDER BY run_at, created_at LIMIT 1""",
                (JobStatus.PENDING.value, now, JobStatus.RUNNING.value, now),
            ).fetchone()
            if row is None:
                self._connection.commit()
                return None
            self._connection.execute(
                """UPDATE jobs SET status = ?, attempts = attempts + 1,
                   lease_token = ?, lease_expires_at = ?, updated_at = ? WHERE id = ?""",
                (JobStatus.RUNNING.value, token, now + lease_seconds, now, row["id"]),
            )
            self._connection.commit()
            return self.get(row["id"])

    def succeed(self, job_id: str, lease_token: str, result: Any = None) -> Job:
        with self._lock:
            self._owned(job_id, lease_token)
            self._connection.execute(
                """UPDATE jobs SET status = ?, result = ?, lease_token = NULL,
                   lease_expires_at = NULL, updated_at = ? WHERE id = ?""",
                (
                    JobStatus.SUCCEEDED.value,
                    json.dumps(result, sort_keys=True),
                    time.time(),
                    job_id,
                ),
            )
            self._connection.commit()
            return self.get(job_id)  # type: ignore[return-value]

    def fail(self, job_id: str, lease_token: str, error: str) -> Job:
        with self._lock:
            row = self._owned(job_id, lease_token)
            status = (
                JobStatus.PENDING
                if row["attempts"] < row["max_attempts"]
                else JobStatus.FAILED
            )
            now = time.time()
            delay = 2 ** max(0, row["attempts"] - 1)
            self._connection.execute(
                """UPDATE jobs SET status = ?, run_at = ?, lease_token = NULL,
                   lease_expires_at = NULL, last_error = ?, updated_at = ? WHERE id = ?""",
                (
                    status.value,
                    now + delay if status is JobStatus.PENDING else now,
                    error,
                    now,
                    job_id,
                ),
            )
            self._connection.commit()
            return self.get(job_id)  # type: ignore[return-value]

    def cancel(self, job_id: str) -> Job | None:
        with self._lock:
            row = self._connection.execute(
                "SELECT * FROM jobs WHERE id = ?", (job_id,)
            ).fetchone()
            if row is None:
                return None
            now = time.time()
            if row["status"] == JobStatus.PENDING.value:
                self._connection.execute(
                    "UPDATE jobs SET status = ?, updated_at = ? WHERE id = ?",
                    (JobStatus.CANCELLED.value, now, job_id),
                )
            elif row["status"] == JobStatus.RUNNING.value:
                self._connection.execute(
                    "UPDATE jobs SET cancellation_requested = 1, updated_at = ? WHERE id = ?",
                    (now, job_id),
                )
            self._connection.commit()
            return self.get(job_id)

    def cancel_claim(self, job_id: str, lease_token: str) -> Job:
        with self._lock:
            self._owned(job_id, lease_token)
            now = time.time()
            self._connection.execute(
                """UPDATE jobs SET status = ?, lease_token = NULL, lease_expires_at = NULL,
                   updated_at = ? WHERE id = ?""",
                (JobStatus.CANCELLED.value, now, job_id),
            )
            self._connection.commit()
            return self.get(job_id)  # type: ignore[return-value]

    def reclaim_expired(self) -> int:
        with self._lock:
            now = time.time()
            cursor = self._connection.execute(
                """UPDATE jobs SET status = CASE WHEN attempts < max_attempts THEN ? ELSE ? END,
                   run_at = ?, lease_token = NULL, lease_expires_at = NULL, updated_at = ?
                   WHERE status = ? AND lease_expires_at <= ?""",
                (
                    JobStatus.PENDING.value,
                    JobStatus.FAILED.value,
                    now,
                    now,
                    JobStatus.RUNNING.value,
                    now,
                ),
            )
            self._connection.commit()
            return cursor.rowcount

    @staticmethod
    def _same_enqueue_request(
        existing: Job,
        job_type: str,
        payload: dict[str, Any],
        max_attempts: int,
        run_at: float | None,
        owner_id: int | None,
        owner_scope: str | None,
    ) -> bool:
        return (
            existing.job_type == job_type
            and existing.payload == payload
            and existing.max_attempts == max_attempts
            and (run_at is None or existing.run_at == run_at)
            and existing.owner_id == owner_id
            and existing.owner_scope == owner_scope
        )

    def _find_key(self, key: str) -> Job | None:
        row = self._connection.execute(
            "SELECT * FROM jobs WHERE idempotency_key = ?", (key,)
        ).fetchone()
        return self._row(row) if row else None

    def _owned(self, job_id: str, lease_token: str) -> sqlite3.Row:
        row = self._connection.execute(
            "SELECT * FROM jobs WHERE id = ?", (job_id,)
        ).fetchone()
        if (
            row is None
            or row["status"] != JobStatus.RUNNING.value
            or row["lease_token"] != lease_token
        ):
            raise ValueError("job lease is no longer valid")
        return row

    @staticmethod
    def _row(row: sqlite3.Row) -> Job:
        return Job(
            id=row["id"],
            job_type=row["job_type"],
            payload=json.loads(row["payload"]),
            status=JobStatus(row["status"]),
            attempts=row["attempts"],
            max_attempts=row["max_attempts"],
            run_at=row["run_at"],
            idempotency_key=row["idempotency_key"],
            lease_token=row["lease_token"],
            lease_expires_at=row["lease_expires_at"],
            cancellation_requested=bool(row["cancellation_requested"]),
            result=json.loads(row["result"]) if row["result"] is not None else None,
            last_error=row["last_error"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
            owner_id=row["owner_id"],
            owner_scope=row["owner_scope"],
        )


Handler = Callable[[dict[str, Any]], Any | Awaitable[Any]]


class LocalJobWorker:
    """Single-process worker with durable claims and cooperative cancellation."""

    def __init__(
        self,
        store: JobStore,
        handlers: dict[str, Handler],
        *,
        lease_seconds: float = 30.0,
        timeout_seconds: float = 60.0,
    ) -> None:
        if lease_seconds <= 0 or timeout_seconds <= 0:
            raise ValueError("lease_seconds and timeout_seconds must be positive")
        self.store = store
        self.handlers = handlers
        self.lease_seconds = lease_seconds
        self.timeout_seconds = timeout_seconds
        self._stop = asyncio.Event()
        self._tasks: dict[str, asyncio.Task[Any]] = {}

    async def run_once_async(self) -> Job | None:
        self.store.reclaim_expired()
        job = self.store.claim(lease_seconds=self.lease_seconds)
        if job is None:
            return None
        task = asyncio.current_task()
        if task is not None:
            self._tasks[job.id] = task
        token = job.lease_token or ""
        try:
            handler = self.handlers.get(job.job_type)
            if handler is None:
                return self.store.fail(
                    job.id, token, f"unknown job type: {job.job_type}"
                )
            if inspect.iscoroutinefunction(handler):
                value = await asyncio.wait_for(
                    handler(job.payload), timeout=self.timeout_seconds
                )
            else:
                value = await asyncio.wait_for(
                    asyncio.to_thread(handler, job.payload),
                    timeout=self.timeout_seconds,
                )
            current = self.store.get(job.id)
            if current is not None and current.cancellation_requested:
                return self.store.cancel_claim(job.id, token)
            return self.store.succeed(job.id, token, value)
        except TimeoutError:
            return self.store.fail(job.id, token, "job timed out")
        except asyncio.CancelledError:
            try:
                self.store.cancel_claim(job.id, token)
            except ValueError:
                pass
            raise
        except Exception as exc:
            return self.store.fail(job.id, token, f"{type(exc).__name__}: {exc}")
        finally:
            self._tasks.pop(job.id, None)

    def enqueue(
        self,
        job_type: str,
        payload: dict[str, Any],
        *,
        idempotency_key: str | None = None,
        max_attempts: int = 3,
        run_at: float | None = None,
        owner_id: int | None = None,
        owner_scope: str | None = None,
    ) -> Job:
        """Expose the producer port without coupling callers to the store."""
        return self.store.enqueue(
            job_type,
            payload,
            idempotency_key=idempotency_key,
            max_attempts=max_attempts,
            run_at=run_at,
            owner_id=owner_id,
            owner_scope=owner_scope,
        )

    def run_once(self) -> Job | None:
        return asyncio.run(self.run_once_async())

    def cancel(self, job_id: str) -> Job | None:
        job = self.store.cancel(job_id)
        task = self._tasks.get(job_id)
        if task is not None and not task.done():
            task.cancel()
        return job

    async def run(self, *, poll_interval: float = 0.25) -> None:
        while not self._stop.is_set():
            if await self.run_once_async() is None:
                try:
                    await asyncio.wait_for(self._stop.wait(), timeout=poll_interval)
                except TimeoutError:
                    pass

    def stop(self) -> None:
        self._stop.set()


__all__ = [
    "IdempotencyConflict",
    "Job",
    "JobStatus",
    "JobStore",
    "LocalJobWorker",
    "SQLiteJobStore",
]
