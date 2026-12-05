"""Process entry point for the durable job consumer."""

from __future__ import annotations

import asyncio
import os
from typing import Any

from .data_pipeline import DatasetSchema, validate_dataset
from .job_queue import LocalJobWorker, SQLiteJobStore


class JobPayloadError(ValueError):
    """Raised when a job payload does not match its registered contract."""


SUPPORTED_JOB_TYPES = frozenset({"noop", "health_check", "risk", "dataset_validation"})


def _object_payload(payload: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise JobPayloadError("payload must be an object")
    return payload


def _noop(payload: dict[str, Any]) -> dict[str, Any]:
    payload = _object_payload(payload)
    if set(payload) - {"value"}:
        raise JobPayloadError("noop payload only accepts 'value'")
    return {"status": "ok", "value": payload.get("value")}


def _health_check(payload: dict[str, Any]) -> dict[str, str]:
    payload = _object_payload(payload)
    if payload:
        raise JobPayloadError("health_check payload must be empty")
    return {"status": "ok"}


def _infra_healthcheck(payload: dict[str, Any]) -> dict[str, str]:
    payload = _object_payload(payload)
    if payload:
        raise JobPayloadError("__infra_healthcheck__ payload must be empty")
    return {"status": "ok"}


def _risk(payload: dict[str, Any]) -> dict[str, Any]:
    payload = _object_payload(payload)
    if set(payload) - {"inventory_id"}:
        raise JobPayloadError("risk payload only accepts 'inventory_id'")
    inventory_id = payload.get("inventory_id")
    if inventory_id is not None and (type(inventory_id) is not int or inventory_id < 1):
        raise JobPayloadError("inventory_id must be a positive integer")
    # Risk evaluation remains an explicit workflow seam; no arbitrary operation is
    # inferred from the payload and no database mutation is performed here.
    return {"status": "accepted", "workflow": "risk", "inventory_id": inventory_id}


def _dataset_validation(payload: dict[str, Any]) -> dict[str, Any]:
    payload = _object_payload(payload)
    if set(payload) != {"records", "schema"}:
        raise JobPayloadError("dataset_validation requires records and schema")
    records = payload["records"]
    schema = payload["schema"]
    if not isinstance(records, list) or not all(
        isinstance(row, dict) for row in records
    ):
        raise JobPayloadError("records must be a list of objects")
    if not isinstance(schema, dict):
        raise JobPayloadError("schema must be an object")
    required = schema.get("required_fields", [])
    non_null = schema.get("non_null", [])
    unique_by = schema.get("unique_by", [])
    version = schema.get("version")
    if (
        not isinstance(version, str)
        or not version
        or not all(
            isinstance(values, list) for values in (required, non_null, unique_by)
        )
        or not all(
            isinstance(name, str) and name
            for values in (required, non_null, unique_by)
            for name in values
        )
    ):
        raise JobPayloadError("schema fields are invalid")
    result = validate_dataset(
        records,
        DatasetSchema(
            version=version,
            required_fields=frozenset(required),
            non_null=frozenset(non_null),
            unique_by=tuple(unique_by),
        ),
    )
    return {
        "status": result.state.value,
        "schema_version": result.schema_version,
        "dataset_hash": result.dataset_hash,
        "issue_count": len(result.issues),
    }


def build_job_handlers() -> dict[str, Any]:
    """Return the closed set of safe, deterministic worker handlers."""
    return {
        "noop": _noop,
        "health_check": _health_check,
        "__infra_healthcheck__": _infra_healthcheck,
        "risk": _risk,
        "dataset_validation": _dataset_validation,
    }


def validate_job_payload(job_type: str, payload: dict[str, Any]) -> None:
    handler = build_job_handlers().get(job_type)
    if handler is None:
        raise JobPayloadError(f"unsupported job type: {job_type}")
    handler(payload)


def main() -> None:
    store = SQLiteJobStore(os.getenv("JOB_QUEUE_PATH", "/tmp/deeppharma-jobs.sqlite3"))
    worker = LocalJobWorker(store, build_job_handlers())
    try:
        asyncio.run(
            worker.run(poll_interval=float(os.getenv("WORKER_POLL_SECONDS", "1")))
        )
    finally:
        store.close()


if __name__ == "__main__":
    main()
