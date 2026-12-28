"""Synthetic-only ingestion and schema validation stage."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any
from uuid import uuid4

from .provenance import content_digest


class DatasetProvenance(StrEnum):
    SYNTHETIC = "synthetic"
    PUBLIC = "public"
    AUTHORIZED = "authorized"


class DatasetState(StrEnum):
    PENDING_VALIDATION = "PENDING_VALIDATION"
    VALIDATED = "VALIDATED"
    REJECTED = "REJECTED"


@dataclass(frozen=True, slots=True)
class DatasetSchema:
    version: str
    required_fields: frozenset[str]
    field_types: Mapping[str, type] = field(default_factory=dict)
    unique_by: tuple[str, ...] = ()
    non_null: frozenset[str] = frozenset()

    def digest(self) -> str:
        return content_digest(
            {
                "version": self.version,
                "required_fields": sorted(self.required_fields),
                "field_types": {
                    k: v.__name__ for k, v in sorted(self.field_types.items())
                },
                "unique_by": list(self.unique_by),
                "non_null": sorted(self.non_null),
            }
        )


@dataclass(frozen=True, slots=True)
class ValidationIssue:
    code: str
    message: str
    row: int | None = None
    field: str | None = None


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


def _matches(value: Any, expected: type) -> bool:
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
                and not _matches(record[name], expected)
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
    return ValidationResult(
        DatasetState.VALIDATED if not issues else DatasetState.REJECTED,
        schema.version,
        content_digest(list(materialized)),
        materialized,
        tuple(issues),
        trace_id or str(uuid4()),
        provenance,
        schema.digest(),
    )
