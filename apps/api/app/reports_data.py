"""Stable report projections for pipeline and integration operations."""

from __future__ import annotations

import csv
import io
from collections.abc import Mapping
from datetime import UTC, datetime
from typing import Any

from .data_pipeline import PreprocessResult, ValidationResult
from .integrations import SyncResult


def _envelope(
    *,
    operation: str,
    trace_id: str,
    status: str,
    source: str | None,
    payload: Mapping[str, Any],
    errors: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    return {
        "operation": operation,
        "trace_id": trace_id,
        "status": status,
        "source": source,
        "generated_at": datetime.now(UTC).isoformat(),
        "errors": errors or [],
        "data": dict(payload),
    }


def validation_report(
    result: ValidationResult, *, source: str | None = None
) -> dict[str, Any]:
    return _envelope(
        operation="validation",
        trace_id=result.trace_id,
        status=result.state.value,
        source=source,
        payload={
            "schema_version": result.schema_version,
            "dataset_hash": result.dataset_hash,
            "records": len(result.records),
            "issue_count": len(result.issues),
            "issues": [issue.as_dict() for issue in result.issues],
        },
    )


def preprocessing_report(
    result: PreprocessResult, *, source: str | None = None
) -> dict[str, Any]:
    errors = [{"code": result.error}] if result.error else []
    return _envelope(
        operation="preprocessing",
        trace_id=result.trace_id,
        status=result.state.value,
        source=source,
        payload={
            "source_hash": result.source_hash,
            "output_hash": result.output_hash,
            "config_version": result.config_version,
            "config_hash": result.config_hash,
            "records": len(result.records),
        },
        errors=errors,
    )


def synchronization_report(result: SyncResult) -> dict[str, Any]:
    return _envelope(
        operation="synchronization",
        trace_id=result.trace_id,
        status=result.state.value,
        source=result.source,
        payload={
            "config_version": result.config_version,
            "source_version": result.source_version,
            "cursor": result.cursor,
            "dataset_hash": result.dataset_hash,
            "fallback_used": result.fallback_used,
            "diff": {
                "added": len(result.diff.added),
                "changed": len(result.diff.changed),
                "removed": len(result.diff.removed),
                "conflicts": len(result.diff.conflicts),
            },
        },
        errors=[{"code": result.error}] if result.error else [],
    )


def report_csv(report: Mapping[str, Any]) -> str:
    """Render a flat, deterministic export without including secret configuration."""
    data = report.get("data", {})
    rows = [
        {
            "operation": report.get("operation"),
            "trace_id": report.get("trace_id"),
            "status": report.get("status"),
            "source": report.get("source"),
            "key": key,
            "value": data[key],
        }
        for key in sorted(data)
    ]
    output = io.StringIO(newline="")
    writer = csv.DictWriter(
        output,
        fieldnames=["operation", "trace_id", "status", "source", "key", "value"],
        lineterminator="\n",
    )
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue()


def collection_csv(items: list[Mapping[str, Any]]) -> str:
    """Render persisted report rows with stable columns and no synthetic values."""
    output = io.StringIO(newline="")
    fields = sorted({key for item in items for key in item}) if items else ["estado"]
    writer = csv.DictWriter(
        output, fieldnames=fields, extrasaction="ignore", lineterminator="\n"
    )
    writer.writeheader()
    writer.writerows(items)
    return output.getvalue()


# Named aliases keep the report seam discoverable for future router registration.
build_validation_report = validation_report
build_preprocessing_report = preprocessing_report
build_sync_report = synchronization_report


__all__ = [
    "build_preprocessing_report",
    "build_sync_report",
    "build_validation_report",
    "preprocessing_report",
    "report_csv",
    "synchronization_report",
    "validation_report",
]
