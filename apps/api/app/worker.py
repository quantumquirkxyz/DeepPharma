"""Payload validation, handlers and the local worker for issue #67.

The worker runs one bounded pass at a time. It never inspects payload values
for evidence: only key names, the payload fingerprint and the result digest
leave the store.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any
from uuid import uuid4

from .evidence import content_digest
from .job_queue import (
    JobRecord,
    JobStateError,
    JobValidationError,
    SQLiteJobStore,
)

MAX_PAYLOAD_BYTES = 64_000
MAX_DRAIN_ITERATIONS = 100

# Fields that must never enter the durable job store.
RESTRICTED_FIELDS = frozenset(
    {
        "diagnostico",
        "documento",
        "email",
        "nombre_completo",
        "patient",
        "patient_id",
        "telefono",
    }
)

JOB_TYPE_REQUIRED_FIELDS: Mapping[str, frozenset[str]] = {
    "sample.echo": frozenset(),
}


class JobHandlerError(Exception):
    """A handler-declared failure with an explicit retry posture."""

    def __init__(self, code: str, *, transient: bool) -> None:
        super().__init__(code)
        self.code = code
        self.transient = transient


@dataclass(frozen=True, slots=True)
class JobContext:
    job_id: str
    run_id: str
    trace_id: str
    attempt: int
    renew: Callable[[], JobRecord]


JobHandler = Callable[[dict[str, Any], JobContext], dict[str, Any]]


def _restricted_paths(value: Any, prefix: str = "") -> list[str]:
    paths: list[str] = []
    if isinstance(value, dict):
        for key, item in value.items():
            path = f"{prefix}.{key}" if prefix else str(key)
            if str(key).lower() in RESTRICTED_FIELDS:
                paths.append(path)
            else:
                paths.extend(_restricted_paths(item, path))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            paths.extend(_restricted_paths(item, f"{prefix}[{index}]"))
    return paths


def validate_job_payload(job_type: str, payload: Any) -> dict[str, Any]:
    """Validate a submitted payload before it is persisted.

    Rejects unknown job types, non-object payloads, oversized or
    non-serializable payloads, restricted fields, and missing required fields.
    """

    if job_type not in JOB_TYPE_REQUIRED_FIELDS:
        raise JobValidationError(
            "UNKNOWN_JOB_TYPE", "El tipo de job no está registrado"
        )
    if not isinstance(payload, dict):
        raise JobValidationError(
            "INVALID_PAYLOAD", "El payload debe ser un objeto JSON"
        )
    try:
        encoded = json.dumps(payload, ensure_ascii=True, sort_keys=True)
    except (TypeError, ValueError) as exc:
        raise JobValidationError(
            "UNSERIALIZABLE_PAYLOAD", "El payload no es serializable"
        ) from exc
    if len(encoded.encode("utf-8")) > MAX_PAYLOAD_BYTES:
        raise JobValidationError(
            "PAYLOAD_TOO_LARGE", "El payload supera el límite permitido"
        )
    restricted = _restricted_paths(payload)
    if restricted:
        raise JobValidationError(
            "RESTRICTED_FIELD",
            f"El payload contiene campos restringidos: {', '.join(sorted(restricted))}",
        )
    missing = JOB_TYPE_REQUIRED_FIELDS[job_type] - payload.keys()
    if missing:
        raise JobValidationError(
            "MISSING_FIELD",
            f"Faltan campos requeridos: {', '.join(sorted(missing))}",
        )
    return dict(payload)


def _echo(payload: dict[str, Any], context: JobContext) -> dict[str, Any]:
    return {
        "jobId": context.job_id,
        "runId": context.run_id,
        "payloadDigest": content_digest(payload),
    }


def build_job_handlers() -> dict[str, JobHandler]:
    """Return the production handler registry.

    Test doubles that force transient or permanent failures belong in test
    support and are injected through ``LocalJobWorker(handlers=...)``; they must
    not be reachable as public job types.
    """

    return {"sample.echo": _echo}


class LocalJobWorker:
    """Single-host worker that drains claimable jobs one at a time."""

    def __init__(
        self,
        store: SQLiteJobStore,
        handlers: Mapping[str, JobHandler] | None = None,
        *,
        worker_id: str | None = None,
    ) -> None:
        self.store = store
        self.handlers = dict(handlers or build_job_handlers())
        self.worker_id = worker_id or f"worker_{uuid4().hex}"

    def process_once(self) -> JobRecord | None:
        claimed = self.store.claim(self.worker_id)
        if claimed is None:
            return None
        record, payload = claimed
        handler = self.handlers.get(record.job_type)
        if handler is None:
            return self.store.fail(
                record.job_id,
                self.worker_id,
                "UNKNOWN_JOB_TYPE",
                transient=False,
            )
        # Idempotent boundary: a already-committed effect is never re-executed,
        # even if a crash left the job lease unexpired/unfinished.
        if (
            self.store.effect_for(record.scope, record.job_type, record.idempotency_key)
            is not None
        ):
            return self.store.complete(
                record.job_id, self.worker_id, {"recoveredEffect": True}
            )
        context = JobContext(
            job_id=record.job_id,
            run_id=record.run_id,
            trace_id=record.trace_id,
            attempt=record.attempts,
            renew=lambda: self.store.renew_lease(record.job_id, self.worker_id),
        )
        try:
            result = handler(payload, context)
        except JobStateError:
            # The handler tried to renew a lease another worker now owns.
            return None
        except JobHandlerError as exc:
            return self.store.fail(
                record.job_id,
                self.worker_id,
                exc.code,
                transient=exc.transient,
            )
        except Exception:  # noqa: BLE001 - a handler failure must not kill the worker
            return self.store.fail(
                record.job_id,
                self.worker_id,
                "HANDLER_ERROR",
                transient=True,
            )
        try:
            return self.store.complete(record.job_id, self.worker_id, result)
        except JobStateError:
            # Another worker recovered the expired lease; it owns the effect now.
            return None

    def drain(self, *, max_iterations: int = MAX_DRAIN_ITERATIONS) -> list[JobRecord]:
        """Process bounded batches until no claimable job remains."""

        processed: list[JobRecord] = []
        for _ in range(max_iterations):
            result = self.process_once()
            if result is None:
                break
            processed.append(result)
        return processed


__all__ = [
    "MAX_PAYLOAD_BYTES",
    "RESTRICTED_FIELDS",
    "JobContext",
    "JobHandler",
    "JobHandlerError",
    "LocalJobWorker",
    "build_job_handlers",
    "validate_job_payload",
]
