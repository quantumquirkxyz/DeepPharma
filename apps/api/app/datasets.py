import hashlib
import json
from typing import Any
from uuid import uuid4

from fastapi import APIRouter, Depends, Header, HTTPException, Security
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import func, select, update
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from .auth import authorized_center_ids, get_current_user
from .contracts import DatasetState, page_limit
from .database import get_db
from .models import (
    CentroSalud,
    ConjuntoDatos,
    InventarioActual,
    Medicamento,
    RegistroInventario,
    Usuario,
)

router = APIRouter(prefix="/api/v1/datasets", tags=["datasets"])


class DatasetPayload(BaseModel):
    version: str = Field(min_length=1, max_length=80)
    fuente: str = Field(min_length=1, max_length=200)
    registros: list[dict[str, Any]]
    limitaciones: list[str] = Field(default_factory=list, max_length=20)
    estado: DatasetState | None = None


class ValidationIssue(BaseModel):
    fila: int
    codigo: str
    mensaje: str


class DatasetValidationResult(BaseModel):
    dataset_id: int
    estado: DatasetState
    registros: int
    errores: list[ValidationIssue]
    limitaciones: list[str] = Field(default_factory=list)
    trace_id: str | None = Field(default=None, serialization_alias="traceId")


class DatasetRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    dataset_id: int = Field(validation_alias="id", serialization_alias="datasetId")
    version: str
    fuente: str
    estado: DatasetState
    registros: int
    errores: int
    datos: list[dict[str, Any]]
    limitaciones: list[str] = Field(default_factory=list)
    trace_id: str | None = Field(default=None, serialization_alias="traceId")


REQUIRED_FIELDS = {"medicamento_id", "centro_salud_id", "stock_actual"}


def _strict_integer(value: Any) -> int:
    """The API contract accepts JSON integers only, never coercible values."""
    if type(value) is int:
        return value
    raise ValueError("expected a JSON integer")


def validate_records(
    records: list[dict[str, Any]], db: Session
) -> tuple[list[ValidationIssue], list[dict[str, Any]]]:
    issues: list[ValidationIssue] = []
    normalized: list[dict[str, Any]] = []
    seen: set[tuple[int, int]] = set()
    medication_ids = {item.id for item in db.query(Medicamento).all()}
    center_ids = {item.id for item in db.query(CentroSalud).all()}

    for row_number, record in enumerate(records, start=1):
        missing = REQUIRED_FIELDS - record.keys()
        if missing:
            issues.append(
                ValidationIssue(
                    fila=row_number,
                    codigo="MISSING_FIELD",
                    mensaje=f"Faltan campos: {', '.join(sorted(missing))}",
                )
            )
            continue
        try:
            medication_id = _strict_integer(record["medicamento_id"])
            center_id = _strict_integer(record["centro_salud_id"])
            stock = _strict_integer(record["stock_actual"])
        except (TypeError, ValueError):
            issues.append(
                ValidationIssue(
                    fila=row_number,
                    codigo="INVALID_TYPE",
                    mensaje="Los identificadores y el stock deben ser enteros",
                )
            )
            continue

        normalized_record = {
            **record,
            "medicamento_id": medication_id,
            "centro_salud_id": center_id,
            "stock_actual": stock,
        }
        normalized.append(normalized_record)
        key = (medication_id, center_id)
        if stock < 0:
            issues.append(
                ValidationIssue(
                    fila=row_number,
                    codigo="NEGATIVE_STOCK",
                    mensaje="El stock no puede ser negativo",
                )
            )
        if medication_id not in medication_ids:
            issues.append(
                ValidationIssue(
                    fila=row_number,
                    codigo="UNKNOWN_MEDICINE",
                    mensaje="El medicamento no existe",
                )
            )
        if center_id not in center_ids:
            issues.append(
                ValidationIssue(
                    fila=row_number,
                    codigo="UNKNOWN_CENTER",
                    mensaje="El centro de salud no existe",
                )
            )
        if key in seen:
            issues.append(
                ValidationIssue(
                    fila=row_number,
                    codigo="DUPLICATE_KEY",
                    mensaje="La combinación medicamento-centro está duplicada",
                )
            )
        seen.add(key)
    return issues, normalized


def filter_authorized_records(
    records: list[dict[str, Any]], centers: set[int]
) -> list[dict[str, Any]]:
    """Project dataset content to the caller's explicit center scope."""
    return [record for record in records if record.get("centro_salud_id") in centers]


def _authorized_records(records: list[dict[str, Any]], centers: set[int]) -> None:
    if not centers:
        raise HTTPException(
            status_code=403, detail="Centro fuera del ámbito autorizado"
        )
    for record in records:
        try:
            center_id = _strict_integer(record.get("centro_salud_id"))
        except (TypeError, ValueError):
            raise HTTPException(
                status_code=422, detail="centro_salud_id inválido"
            ) from None
        if center_id not in centers:
            raise HTTPException(
                status_code=403, detail="Centro fuera del ámbito autorizado"
            )


def _apply_valid_records(
    records: list[dict[str, Any]], db: Session, user: Usuario, trace_id: str
) -> None:
    """Apply a validated, already-authorized dataset inside the active transaction."""
    for record in records:
        inventory = db.scalars(
            select(InventarioActual).where(
                InventarioActual.medicamento_id == record["medicamento_id"],
                InventarioActual.centro_salud_id == record["centro_salud_id"],
            )
        ).one_or_none()
        previous_stock = inventory.stock_actual if inventory else 0
        if inventory is None:
            inventory = InventarioActual(
                medicamento_id=record["medicamento_id"],
                centro_salud_id=record["centro_salud_id"],
                stock_actual=record["stock_actual"],
            )
            db.add(inventory)
            db.flush()
        else:
            expected_version = record.get("expected_version")
            if type(expected_version) is not int or expected_version < 1:
                raise HTTPException(
                    status_code=422,
                    detail="expected_version es obligatorio para actualizar inventario",
                )
            result = db.execute(
                update(InventarioActual)
                .where(
                    InventarioActual.id == inventory.id,
                    InventarioActual.version == expected_version,
                )
                .values(
                    stock_actual=record["stock_actual"],
                    version=InventarioActual.version + 1,
                    actualizado_en=func.now(),
                )
            )
            if result.rowcount != 1:
                raise SQLAlchemyError("conflicto de versión de inventario")
            db.refresh(inventory)

        db.add(
            RegistroInventario(
                inventario_id=inventory.id,
                stock_anterior=previous_stock,
                stock_nuevo=record["stock_actual"],
                fuente="DATASET",
                actor=user.username,
                trace_id=trace_id,
                periodo=inventory.periodo,
                version=inventory.version,
                estado="ACTUAL",
                actualizado_en=inventory.actualizado_en,
            )
        )


def _payload_fingerprint(payload: DatasetPayload) -> str:
    canonical = json.dumps(
        payload.model_dump(mode="json"),
        ensure_ascii=True,
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(canonical.encode()).hexdigest()


def _replay_dataset(
    existing: ConjuntoDatos,
    fingerprint: str,
    user: Usuario,
    scope: str,
    operation: str,
) -> DatasetValidationResult:
    same_request = (
        existing.idempotency_fingerprint == fingerprint
        and existing.idempotency_user_id == user.id
        and existing.idempotency_scope == scope
        and existing.idempotency_operation == operation
    )
    if not same_request:
        raise HTTPException(
            status_code=409, detail="Idempotency-Key ya usado para otra carga o ámbito"
        )
    return DatasetValidationResult(
        dataset_id=existing.id,
        estado=existing.estado,
        registros=existing.registros,
        errores=[
            ValidationIssue.model_validate(item)
            for item in (existing.error_details or [])
        ],
        limitaciones=existing.limitaciones or [],
        trace_id=existing.trace_id,
    )


def _persist_dataset(
    payload: DatasetPayload,
    db: Session,
    user: Usuario,
    trace_id: str,
    idempotency_key: str | None = None,
    operation: str = "create",
) -> DatasetValidationResult:
    scope = ",".join(
        str(center_id) for center_id in sorted(authorized_center_ids(user))
    )
    fingerprint = _payload_fingerprint(payload)
    _authorized_records(payload.registros, authorized_center_ids(user))
    if idempotency_key:
        existing = db.scalar(
            select(ConjuntoDatos).where(
                ConjuntoDatos.idempotency_key == idempotency_key
            )
        )
        if existing is not None:
            return _replay_dataset(existing, fingerprint, user, scope, operation)
    issues, records = validate_records(payload.registros, db)
    dataset = ConjuntoDatos(
        version=payload.version,
        fuente=payload.fuente,
        estado=(
            payload.estado
            if payload.estado is not None
            else DatasetState.EMPTY
            if not payload.registros
            else DatasetState.REJECTED
            if issues
            else DatasetState.VALID
        ),
        registros=len(payload.registros),
        errores=len(issues),
        datos=records,
        trace_id=trace_id,
        idempotency_key=idempotency_key,
        idempotency_fingerprint=fingerprint,
        idempotency_user_id=user.id,
        idempotency_scope=scope,
        idempotency_operation=operation,
        error_details=[issue.model_dump() for issue in issues],
        limitaciones=payload.limitaciones,
    )
    try:
        db.add(dataset)
        if not issues:
            _apply_valid_records(records, db, user, trace_id)
        db.commit()
    except SQLAlchemyError as error:
        db.rollback()
        if idempotency_key:
            existing = db.scalar(
                select(ConjuntoDatos).where(
                    ConjuntoDatos.idempotency_key == idempotency_key
                )
            )
            if existing is not None:
                return _replay_dataset(existing, fingerprint, user, scope, operation)
        detail = (
            "Conflicto de concurrencia; reintente con la versión actual"
            if "versión" in str(error)
            else "No se pudo aplicar el dataset; no se realizaron cambios"
        )
        raise HTTPException(status_code=409, detail=detail) from error
    db.refresh(dataset)
    return DatasetValidationResult(
        dataset_id=dataset.id,
        estado=dataset.estado,
        registros=dataset.registros,
        errores=issues,
        limitaciones=dataset.limitaciones or [],
        trace_id=trace_id,
    )


@router.get("", response_model=list[DatasetRead])
def list_datasets(
    limit: int = page_limit(),
    db: Session = Depends(get_db),
    user: Usuario = Security(get_current_user, scopes=["inventory:read"]),
) -> list[ConjuntoDatos]:
    centers = authorized_center_ids(user)
    if not centers:
        return []
    datasets = db.scalars(
        select(ConjuntoDatos).order_by(ConjuntoDatos.id).limit(limit)
    ).all()
    projected: list[DatasetRead] = []
    for dataset in datasets:
        records = filter_authorized_records(dataset.datos or [], centers)
        if records:
            projected.append(
                DatasetRead.model_validate(
                    {
                        "id": dataset.id,
                        "version": dataset.version,
                        "fuente": dataset.fuente,
                        "estado": dataset.estado,
                        "registros": len(records),
                        "errores": dataset.errores,
                        "datos": records,
                        "limitaciones": dataset.limitaciones or [],
                        "trace_id": dataset.trace_id,
                    }
                )
            )
    return projected


@router.post("", response_model=DatasetValidationResult)
def create_dataset(
    payload: DatasetPayload,
    db: Session = Depends(get_db),
    user: Usuario = Security(get_current_user, scopes=["inventory:write"]),
    trace_id: str | None = Header(default=None, alias="X-Trace-Id"),
    idempotency_key: str = Header(
        ..., min_length=1, max_length=160, alias="Idempotency-Key"
    ),
) -> DatasetValidationResult:
    return _persist_dataset(
        payload, db, user, trace_id or str(uuid4()), idempotency_key, "create"
    )


@router.post("/validate", response_model=DatasetValidationResult)
def validate_dataset(
    payload: DatasetPayload,
    db: Session = Depends(get_db),
    user: Usuario = Security(get_current_user, scopes=["inventory:write"]),
    trace_id: str | None = Header(default=None, alias="X-Trace-Id"),
    idempotency_key: str = Header(
        ..., min_length=1, max_length=160, alias="Idempotency-Key"
    ),
) -> DatasetValidationResult:
    return _persist_dataset(
        payload, db, user, trace_id or str(uuid4()), idempotency_key, "validate"
    )
