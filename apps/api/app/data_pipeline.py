"""Safe, reproducible dataset pipeline primitives for CU-01, CU-07 and CU-08."""

from __future__ import annotations

import csv
import io
import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any
from uuid import uuid4

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from .evidence import DatasetProvenance, canonical_json, content_digest


class DatasetError(ValueError):
    def __init__(
        self, code: str, message: str, *, details: Sequence[dict[str, Any]] = ()
    ) -> None:
        super().__init__(message)
        self.code, self.message, self.details = code, message, list(details)


class DatasetState(StrEnum):
    PENDING_VALIDATION = "PENDING_VALIDATION"
    VALIDATED = "VALIDATED"
    REJECTED = "REJECTED"
    FAILED = "FAILED"


def dataset_hash(records: Sequence[Mapping[str, Any]]) -> str:
    return content_digest(list(records))


def load_dataset(
    payload: bytes | str, format: str, *, max_bytes: int = 25_000_000
) -> list[dict[str, Any]]:
    raw = payload.encode() if isinstance(payload, str) else payload
    if len(raw) > max_bytes:
        raise DatasetError("PAYLOAD_TOO_LARGE", "El archivo supera el límite permitido")
    normalized = format.lower().lstrip(".")
    if normalized not in {"json", "csv"}:
        raise DatasetError("UNSUPPORTED_FORMAT", "Formato no soportado; use JSON o CSV")
    try:
        text = raw.decode("utf-8-sig")
        if "\x00" in text:
            raise ValueError("NUL byte")
        if normalized == "json":
            value = json.loads(text)
            records = value.get("records") if isinstance(value, dict) else value
            if not isinstance(records, list) or not all(
                isinstance(item, dict) for item in records
            ):
                raise ValueError("JSON debe contener una lista de objetos")
            return [dict(item) for item in records]
        reader = csv.DictReader(io.StringIO(text, newline=""))
        if not reader.fieldnames or any(not name for name in reader.fieldnames):
            raise ValueError("CSV sin encabezado válido")
        if len(set(reader.fieldnames)) != len(reader.fieldnames):
            raise ValueError("CSV con columnas duplicadas")
        return [dict(row) for row in reader]
    except (UnicodeDecodeError, json.JSONDecodeError, csv.Error, ValueError) as exc:
        raise DatasetError(
            "UNREADABLE_FILE",
            "No se pudo leer el archivo",
            details=[{"reason": str(exc)}],
        ) from exc


@dataclass(frozen=True, slots=True)
class DatasetSchema:
    version: str
    required_fields: frozenset[str]
    field_types: Mapping[str, type] = field(default_factory=dict)
    unique_by: tuple[str, ...] = ()
    non_null: frozenset[str] = frozenset()
    ranges: Mapping[str, tuple[float | None, float | None]] = field(
        default_factory=dict
    )

    def digest(self) -> str:
        return content_digest(
            {
                "version": self.version,
                "required_fields": sorted(self.required_fields),
                "field_types": {
                    name: expected.__name__
                    for name, expected in sorted(self.field_types.items())
                },
                "unique_by": list(self.unique_by),
                "non_null": sorted(self.non_null),
                "ranges": self.ranges,
            }
        )


class SchemaRegistry:
    def __init__(self) -> None:
        self._schemas: dict[str, DatasetSchema] = {}

    def register(self, schema: DatasetSchema) -> DatasetSchema:
        if not schema.version.strip():
            raise DatasetError(
                "INVALID_SCHEMA", "La versión del esquema es obligatoria"
            )
        if schema.version in self._schemas:
            raise DatasetError(
                "SCHEMA_VERSION_EXISTS", "La versión del esquema ya existe"
            )
        self._schemas[schema.version] = schema
        return schema

    def get(self, version: str) -> DatasetSchema:
        try:
            return self._schemas[version]
        except KeyError as exc:
            raise DatasetError(
                "SCHEMA_NOT_FOUND", "No existe la versión de esquema solicitada"
            ) from exc


@dataclass(frozen=True, slots=True)
class ValidationIssue:
    code: str
    message: str
    row: int | None = None
    field: str | None = None

    def as_dict(self) -> dict[str, Any]:
        return {
            "code": self.code,
            "message": self.message,
            "row": self.row,
            "field": self.field,
        }


@dataclass(frozen=True, slots=True)
class ValidationResult:
    state: DatasetState
    schema_version: str
    dataset_hash: str
    records: tuple[dict[str, Any], ...]
    issues: tuple[ValidationIssue, ...]
    trace_id: str
    provenance: DatasetProvenance
    schema_digest: str

    @property
    def valid(self) -> bool:
        return self.state is DatasetState.VALIDATED


def _type_matches(value: Any, expected: type) -> bool:
    if expected is int:
        return type(value) is int
    if expected is float:
        return type(value) in {int, float} and type(value) is not bool
    return isinstance(value, expected)


def validate_dataset(
    records: Sequence[Mapping[str, Any]],
    schema: DatasetSchema,
    *,
    trace_id: str | None = None,
    provenance: DatasetProvenance = DatasetProvenance.SYNTHETIC,
) -> ValidationResult:
    trace = trace_id or str(uuid4())
    materialized = tuple(dict(record) for record in records)
    issues: list[ValidationIssue] = []
    seen: set[tuple[Any, ...]] = set()
    for row_number, record in enumerate(materialized, 1):
        for name in sorted(schema.required_fields - record.keys()):
            issues.append(
                ValidationIssue(
                    "MISSING_FIELD", "Falta un campo requerido", row_number, name
                )
            )
        for name in sorted(schema.non_null):
            if name in record and record[name] is None:
                issues.append(
                    ValidationIssue(
                        "NULL_VALUE", "El campo no puede ser nulo", row_number, name
                    )
                )
        for name, expected in schema.field_types.items():
            if (
                name in record
                and record[name] is not None
                and not _type_matches(record[name], expected)
            ):
                issues.append(
                    ValidationIssue(
                        "INVALID_TYPE",
                        "Tipo incompatible con el esquema",
                        row_number,
                        name,
                    )
                )
        if schema.unique_by and all(name in record for name in schema.unique_by):
            key = tuple(record[name] for name in schema.unique_by)
            if key in seen:
                issues.append(
                    ValidationIssue(
                        "DUPLICATE",
                        "Clave duplicada",
                        row_number,
                        ",".join(schema.unique_by),
                    )
                )
            seen.add(key)
        for name, (minimum, maximum) in schema.ranges.items():
            value = record.get(name)
            if (
                isinstance(value, (int, float))
                and not isinstance(value, bool)
                and (
                    (minimum is not None and value < minimum)
                    or (maximum is not None and value > maximum)
                )
            ):
                issues.append(
                    ValidationIssue(
                        "OUT_OF_RANGE", "Valor fuera de rango", row_number, name
                    )
                )
    return ValidationResult(
        DatasetState.VALIDATED if not issues else DatasetState.REJECTED,
        schema.version,
        dataset_hash(materialized),
        materialized,
        tuple(issues),
        trace,
        provenance,
        schema.digest(),
    )


@dataclass(frozen=True, slots=True)
class PreprocessConfig:
    version: str
    operations: tuple[str, ...] = ()
    fill_values: Mapping[str, Any] = field(default_factory=dict)
    leakage_fields: frozenset[str] = frozenset()
    scope: Mapping[str, Any] = field(default_factory=dict)

    def fingerprint(self) -> str:
        value = {
            "version": self.version,
            "operations": self.operations,
            "fill_values": self.fill_values,
            "leakage_fields": sorted(self.leakage_fields),
            "scope": self.scope,
        }
        return content_digest(value)


@dataclass(frozen=True, slots=True)
class PreprocessResult:
    state: DatasetState
    source_hash: str
    output_hash: str | None
    records: tuple[dict[str, Any], ...]
    config_version: str
    config_hash: str
    trace_id: str
    provenance: DatasetProvenance
    schema_digest: str
    error: str | None = None


def preprocess_dataset(
    validation: ValidationResult,
    config: PreprocessConfig,
    *,
    trace_id: str | None = None,
) -> PreprocessResult:
    trace = trace_id or validation.trace_id
    config_hash = config.fingerprint()
    if not validation.valid:
        return PreprocessResult(
            DatasetState.REJECTED,
            validation.dataset_hash,
            None,
            (),
            config.version,
            config_hash,
            trace,
            validation.provenance,
            validation.schema_digest,
            "DATASET_NOT_VALIDATED",
        )
    if validation.dataset_hash != dataset_hash(validation.records):
        return PreprocessResult(
            DatasetState.FAILED,
            validation.dataset_hash,
            None,
            (),
            config.version,
            config_hash,
            trace,
            validation.provenance,
            validation.schema_digest,
            "SOURCE_HASH_MISMATCH",
        )
    if config.leakage_fields:
        return PreprocessResult(
            DatasetState.REJECTED,
            validation.dataset_hash,
            None,
            (),
            config.version,
            config_hash,
            trace,
            validation.provenance,
            validation.schema_digest,
            "INFORMATION_LEAKAGE",
        )
    result = [dict(row) for row in validation.records]
    try:
        for operation in config.operations:
            if operation == "drop_nulls":
                result = [
                    row
                    for row in result
                    if all(value is not None for value in row.values())
                ]
            elif operation == "fill_nulls":
                result = [
                    {
                        key: config.fill_values.get(key, value)
                        if value is None
                        else value
                        for key, value in row.items()
                    }
                    for row in result
                ]
            elif operation == "sort":
                result.sort(key=canonical_json)
            elif operation == "normalize_numeric":
                if not result:
                    raise DatasetError(
                        "INSUFFICIENT_RESULT", "El resultado preprocesado está vacío"
                    )
                numeric = [
                    key
                    for key in result[0]
                    if result
                    and all(
                        isinstance(row.get(key), (int, float))
                        and not isinstance(row.get(key), bool)
                        for row in result
                    )
                ]
                for key in numeric:
                    values = [float(row[key]) for row in result]
                    low, high = min(values), max(values)
                    for row in result:
                        row[key] = (
                            0.0
                            if high == low
                            else (float(row[key]) - low) / (high - low)
                        )
            else:
                raise DatasetError(
                    "INVALID_TRANSFORMATION", "Transformación no permitida"
                )
        if not result:
            raise DatasetError(
                "INSUFFICIENT_RESULT", "El resultado preprocesado está vacío"
            )
    except (DatasetError, TypeError, ValueError) as exc:
        return PreprocessResult(
            DatasetState.FAILED,
            validation.dataset_hash,
            None,
            (),
            config.version,
            config_hash,
            trace,
            validation.provenance,
            validation.schema_digest,
            getattr(exc, "code", "TRANSFORMATION_ERROR"),
        )
    frozen = tuple(result)
    return PreprocessResult(
        DatasetState.VALIDATED,
        validation.dataset_hash,
        dataset_hash(frozen),
        frozen,
        config.version,
        config_hash,
        trace,
        validation.provenance,
        validation.schema_digest,
    )


class DatasetRepository:
    def __init__(self) -> None:
        self._items: dict[str, ValidationResult] = {}

    def register(
        self,
        source: str,
        records: Sequence[Mapping[str, Any]],
        schema: DatasetSchema,
        *,
        trace_id: str | None = None,
    ) -> ValidationResult:
        checked = validate_dataset(records, schema, trace_id=trace_id)
        pending = ValidationResult(
            DatasetState.PENDING_VALIDATION,
            checked.schema_version,
            checked.dataset_hash,
            checked.records,
            checked.issues,
            checked.trace_id,
            checked.provenance,
            checked.schema_digest,
        )
        self._items[source] = pending
        return pending

    def get(self, source: str) -> ValidationResult:
        return self._items[source]

    def validate(self, source: str, schema: DatasetSchema) -> ValidationResult:
        current = self._items[source]
        result = validate_dataset(current.records, schema, trace_id=current.trace_id)
        self._items[source] = result
        return result


class DatasetRequest(BaseModel):
    source: str = Field(min_length=1)
    format: str = Field(min_length=1)
    schema_version: str = Field(min_length=1)
    provenance: DatasetProvenance = DatasetProvenance.SYNTHETIC
    content: str


pipeline_router = APIRouter(prefix="/api/v1/pipeline", tags=["data-pipeline"])


@pipeline_router.post("/load")
def load_route(request: DatasetRequest) -> dict[str, Any]:
    try:
        records = load_dataset(request.content, request.format)
    except DatasetError as exc:
        raise HTTPException(
            422,
            detail={"code": exc.code, "message": exc.message, "details": exc.details},
        ) from exc
    return {
        "source": request.source,
        "state": DatasetState.PENDING_VALIDATION,
        "records": len(records),
        "dataset_hash": dataset_hash(records),
        "schema_version": request.schema_version,
        "schema_digest": content_digest({"version": request.schema_version}),
        "provenance": request.provenance,
    }


__all__ = [
    "DatasetError",
    "DatasetProvenance",
    "DatasetRepository",
    "DatasetSchema",
    "DatasetState",
    "PreprocessConfig",
    "PreprocessResult",
    "SchemaRegistry",
    "ValidationIssue",
    "ValidationResult",
    "canonical_json",
    "dataset_hash",
    "load_dataset",
    "pipeline_router",
    "preprocess_dataset",
    "validate_dataset",
]
