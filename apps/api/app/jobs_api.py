"""HTTP API for durable background jobs."""

from __future__ import annotations

import os
from typing import Any

from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel, Field

from .auth import authorized_center_ids, require_scope
from .job_queue import IdempotencyConflict, Job, SQLiteJobStore
from .models import Usuario
from .worker import SUPPORTED_JOB_TYPES, JobPayloadError, validate_job_payload

router = APIRouter(prefix="/api/v1/jobs", tags=["jobs"])


class JobCreate(BaseModel):
    job_type: str = Field(min_length=1, max_length=120)
    payload: dict[str, Any] = Field(default_factory=dict)
    max_attempts: int = Field(default=3, ge=1, le=10)
    run_at: float | None = Field(default=None, ge=0)


class JobRead(BaseModel):
    id: str
    job_type: str
    payload: dict[str, Any]
    status: str
    attempts: int
    max_attempts: int
    run_at: float
    cancellation_requested: bool
    result: Any = None
    last_error: str | None = None
    created_at: float
    updated_at: float


class JobCancelRead(JobRead):
    pass


JOB_QUEUE_PATH = os.getenv("JOB_QUEUE_PATH", "/tmp/deeppharma-jobs.sqlite3")
job_store = SQLiteJobStore(JOB_QUEUE_PATH)


def _scope_key(user: Usuario) -> str:
    return ",".join(str(center_id) for center_id in sorted(authorized_center_ids(user)))


def _idempotency_key(key: str | None, user: Usuario, scope: str) -> str | None:
    if not key:
        return None
    return f"{user.id}:{scope}:{key}"


def _read(job: Job) -> JobRead:
    return JobRead(
        id=job.id,
        job_type=job.job_type,
        payload=job.payload,
        status=job.status.value,
        attempts=job.attempts,
        max_attempts=job.max_attempts,
        run_at=job.run_at,
        cancellation_requested=job.cancellation_requested,
        result=job.result,
        last_error=job.last_error,
        created_at=job.created_at,
        updated_at=job.updated_at,
    )


def _owned_job(job_id: str, user: Usuario) -> Job:
    job = job_store.get(job_id)
    if job is None or job.owner_id != user.id or job.owner_scope != _scope_key(user):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Job no encontrado"
        )
    return job


@router.post("", response_model=JobRead, status_code=status.HTTP_202_ACCEPTED)
def create_job(
    payload: JobCreate,
    user: Usuario = Depends(require_scope("jobs:write")),
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
) -> JobRead:
    if payload.job_type not in SUPPORTED_JOB_TYPES:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Tipo de job no permitido",
        )
    try:
        validate_job_payload(payload.job_type, payload.payload)
    except JobPayloadError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Payload de job inválido",
        ) from error

    scope = _scope_key(user)
    try:
        job = job_store.enqueue(
            payload.job_type,
            payload.payload,
            idempotency_key=_idempotency_key(idempotency_key, user, scope),
            max_attempts=payload.max_attempts,
            run_at=payload.run_at,
            owner_id=user.id,
            owner_scope=scope,
        )
    except IdempotencyConflict as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Idempotency-Key ya usada para otro job",
        ) from error
    return _read(job)


@router.get("/{job_id}", response_model=JobRead)
def get_job(
    job_id: str, user: Usuario = Depends(require_scope("jobs:read"))
) -> JobRead:
    return _read(_owned_job(job_id, user))


@router.post("/{job_id}/cancel", response_model=JobCancelRead)
def cancel_job(
    job_id: str,
    user: Usuario = Depends(require_scope("jobs:cancel")),
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
) -> JobCancelRead:
    del idempotency_key  # Cancellation is naturally idempotent for a given job.
    _owned_job(job_id, user)
    job = job_store.cancel(job_id)
    if job is None:  # The ownership check above also prevents leaking existence.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Job no encontrado"
        )
    return JobCancelRead(**_read(job).model_dump())


__all__ = ["job_store", "router"]
