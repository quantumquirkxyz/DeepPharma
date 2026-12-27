"""HTTP seam for durable jobs: submit, status and explicit cancellation."""

from __future__ import annotations

import os
import threading
from pathlib import Path
from typing import Annotated, Any, NoReturn

from fastapi import (
    APIRouter,
    Depends,
    Header,
    HTTPException,
    Request,
    Response,
    Security,
)
from pydantic import BaseModel, Field, field_validator

from .auth import authorized_center_ids, get_current_user
from .job_queue import (
    MAX_ATTEMPTS,
    JobConflictError,
    JobError,
    JobNotFoundError,
    JobRecord,
    JobStateError,
    SQLiteJobStore,
)
from .models import Usuario
from .worker import validate_job_payload

router = APIRouter(prefix="/api/v1/jobs", tags=["jobs"])

_store: SQLiteJobStore | None = None
_store_lock = threading.Lock()
_API_ROOT = Path(__file__).resolve().parents[1]


def _resolve_job_database_path(configured_path: str | None) -> str:
    """Resolve local job database paths independently of the process cwd."""

    path = configured_path or "deeppharma_jobs.db"
    if path == ":memory:" or Path(path).is_absolute():
        return path
    return str((_API_ROOT / path).resolve())


def get_job_store() -> SQLiteJobStore:
    """Process-wide local store; tests override this dependency."""

    global _store
    with _store_lock:
        if _store is None:
            _store = SQLiteJobStore(
                _resolve_job_database_path(os.getenv("JOB_DATABASE_PATH")),
                lease_seconds=int(os.getenv("JOB_LEASE_SECONDS", "30")),
                max_attempts=int(os.getenv("JOB_MAX_ATTEMPTS", "3")),
            )
        return _store


def reset_job_store() -> None:
    global _store
    with _store_lock:
        _store = None


class JobCreateRequest(BaseModel):
    scope: str = Field(min_length=1, max_length=120)
    job_type: str = Field(min_length=1, max_length=80)
    payload: dict[str, Any]
    max_attempts: int | None = Field(default=None, ge=1, le=MAX_ATTEMPTS)

    @field_validator("scope")
    @classmethod
    def _scope_is_bounded(cls, value: str) -> str:
        if not value.startswith("center:") or not value.split(":", 1)[1].isdigit():
            raise ValueError("scope debe tener la forma center:<id>")
        return value


class JobRead(BaseModel):
    job_id: str = Field(alias="jobId")
    run_id: str = Field(alias="runId")
    trace_id: str = Field(alias="traceId")
    scope: str
    job_type: str = Field(alias="jobType")
    status: str
    attempts: int
    max_attempts: int = Field(alias="maxAttempts")
    payload_fingerprint: str = Field(alias="payloadFingerprint")
    payload_keys: list[str] = Field(alias="payloadKeys")
    last_error: str | None = Field(default=None, alias="lastError")
    result_digest: str | None = Field(default=None, alias="resultDigest")
    effect_id: str | None = Field(default=None, alias="effectId")
    created_at: str = Field(alias="createdAt")
    updated_at: str = Field(alias="updatedAt")
    completed_at: str | None = Field(default=None, alias="completedAt")
    cancelled_at: str | None = Field(default=None, alias="cancelledAt")


def _to_read(record: JobRecord) -> JobRead:
    return JobRead(**record.public_view())


def _raise_for_job_error(error: JobError) -> NoReturn:
    if isinstance(error, JobNotFoundError):
        raise HTTPException(404, detail=error.message) from error
    if isinstance(error, JobConflictError):
        raise HTTPException(409, detail=error.message) from error
    if isinstance(error, JobStateError):
        raise HTTPException(409, detail=error.message) from error
    raise HTTPException(422, detail=error.message) from error


def _require_scope(user: Usuario, scope: str) -> str:
    """Deny by default: a job scope must be one of the user's centers."""

    try:
        center_id = int(scope.split(":", 1)[1])
    except (IndexError, ValueError) as exc:
        raise HTTPException(
            422, detail="scope debe tener la forma center:<id>"
        ) from exc
    if center_id not in authorized_center_ids(user):
        raise HTTPException(403, detail="El ámbito del job no está autorizado")
    return scope


def _require_job_scope(user: Usuario, record: JobRecord) -> None:
    _require_scope(user, record.scope)


@router.post("", response_model=JobRead, status_code=202)
def create_job(
    body: JobCreateRequest,
    response: Response,
    request: Request,
    idempotency_key: Annotated[
        str, Header(min_length=1, max_length=160, alias="Idempotency-Key")
    ],
    trace_id: Annotated[str | None, Header(alias="X-Trace-Id")] = None,
    user: Usuario = Security(get_current_user, scopes=["inventory:write"]),
    store: SQLiteJobStore = Depends(get_job_store),
) -> JobRead:
    scope = _require_scope(user, body.scope)
    try:
        payload = validate_job_payload(body.job_type, body.payload)
        record, created = store.create_job(
            scope=scope,
            job_type=body.job_type,
            idempotency_key=idempotency_key,
            payload=payload,
            max_attempts=body.max_attempts,
            trace_id=trace_id or getattr(request.state, "trace_id", None),
        )
    except JobError as error:
        _raise_for_job_error(error)
    if not created:
        response.status_code = 200
    return _to_read(record)


@router.get("/{job_id}", response_model=JobRead)
def get_job(
    job_id: str,
    user: Usuario = Security(get_current_user, scopes=["inventory:read"]),
    store: SQLiteJobStore = Depends(get_job_store),
) -> JobRead:
    try:
        record = store.get(job_id)
    except JobError as error:
        _raise_for_job_error(error)
    _require_job_scope(user, record)
    return _to_read(record)


@router.post("/{job_id}/cancel", response_model=JobRead)
def cancel_job(
    job_id: str,
    user: Usuario = Security(get_current_user, scopes=["inventory:write"]),
    store: SQLiteJobStore = Depends(get_job_store),
) -> JobRead:
    try:
        record = store.get(job_id)
    except JobError as error:
        _raise_for_job_error(error)
    _require_job_scope(user, record)
    try:
        return _to_read(store.cancel(job_id))
    except JobError as error:
        _raise_for_job_error(error)


__all__ = [
    "JobCreateRequest",
    "JobRead",
    "cancel_job",
    "create_job",
    "get_job",
    "get_job_store",
    "reset_job_store",
    "router",
]
