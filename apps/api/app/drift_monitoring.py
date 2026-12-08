"""Deterministic ML quality and drift monitoring port.

Observations are local, synthetic/public/authorized evidence. They never assert
production availability, clinical validity or institutional performance, and the
stored claim boundaries keep those dimensions explicitly separate.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from sqlalchemy import JSON, DateTime, Index, String, select
from sqlalchemy.orm import Mapped, Session, mapped_column

from .model_registry import RegisteredModel, RegistryBase

EVIDENCE_SCOPE = "local-synthetic-academic"

# Distinct, non-claimed dimensions. Drift or performance evidence never proves
# that the service is available or that a model is clinically valid.
CLAIM_BOUNDARIES: dict[str, bool] = {
    "production_availability": False,
    "clinical_validity": False,
    "institutional_performance": False,
}


class DriftObservation(RegistryBase):
    __tablename__ = "drift_observations"
    __table_args__ = (
        Index("ix_drift_observations_model_time", "model_id", "observed_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    model_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    dataset_id: Mapped[str] = mapped_column(String(120), nullable=False)
    reference_dataset_id: Mapped[str] = mapped_column(String(120), nullable=False)
    observed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    input_quality: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    feature_distributions: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    target_distribution: Mapped[dict[str, Any] | None] = mapped_column(
        JSON, nullable=True
    )
    performance_metrics: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    comparison: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    alert_reference: Mapped[str | None] = mapped_column(String(64), nullable=True)
    alert_state: Mapped[str] = mapped_column(String(20), nullable=False)
    evidence_scope: Mapped[str] = mapped_column(String(60), nullable=False)
    claim_boundaries: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)


def _number(value: Any) -> float | None:
    return (
        float(value)
        if isinstance(value, (int, float)) and not isinstance(value, bool)
        else None
    )


def compare_baseline(
    baseline: dict[str, Any],
    observed: dict[str, Any],
    thresholds: dict[str, float] | None = None,
) -> dict[str, Any]:
    """Compare numeric baseline leaves and return stable, non-fabricated findings."""

    thresholds = thresholds or {}
    keys = sorted(set(baseline) | set(observed))
    metrics: dict[str, Any] = {}
    findings: list[str] = []
    for key in keys:
        expected, actual = _number(baseline.get(key)), _number(observed.get(key))
        if expected is None or actual is None:
            metrics[key] = {
                "baseline": baseline.get(key),
                "observed": observed.get(key),
                "status": "unavailable",
            }
            continue
        delta = actual - expected
        limit = float(thresholds.get(key, thresholds.get("default", 0.0)))
        drifted = abs(delta) > limit
        metrics[key] = {
            "baseline": expected,
            "observed": actual,
            "delta": delta,
            "threshold": limit,
            "drifted": drifted,
        }
        if drifted:
            findings.append(key)
    return {
        "metrics": metrics,
        "drifted_metrics": findings,
        "drift_detected": bool(findings),
    }


class DriftMonitoringService:
    """Port for recording quality, distributions and partitioned performance."""

    def __init__(self, session: Session, clock=None):
        self.session = session
        self.clock = clock or (lambda: datetime.now(UTC))

    def record(
        self,
        *,
        model_id: str,
        dataset_id: str,
        reference_dataset_id: str,
        input_quality: dict[str, Any],
        feature_distributions: dict[str, Any],
        target_distribution: dict[str, Any] | None = None,
        performance_metrics: dict[str, Any] | None = None,
        thresholds: dict[str, float] | None = None,
        observed_metrics: dict[str, Any] | None = None,
        observed_at: datetime | None = None,
        alert_reference: str | None = None,
    ) -> DriftObservation:
        model = self.session.get(RegisteredModel, model_id)
        if model is None:
            raise ValueError("model not found")
        if not dataset_id or not reference_dataset_id:
            raise ValueError("dataset and reference dataset are required")
        comparison = compare_baseline(
            model.baseline, observed_metrics or {}, thresholds
        )
        status = "drifted" if comparison["drift_detected"] else "stable"
        # ADR-026 expects degradation alerts. Without a linked alert, record the
        # handoff as pending instead of implying the alert lifecycle received it.
        if status == "stable":
            alert_state = "not_required"
        elif alert_reference:
            alert_state = "linked"
        else:
            alert_state = "pending_handoff"
        observation = DriftObservation(
            model_id=model_id,
            dataset_id=dataset_id,
            reference_dataset_id=reference_dataset_id,
            observed_at=observed_at or self.clock(),
            input_quality=input_quality,
            feature_distributions=feature_distributions,
            target_distribution=target_distribution,
            performance_metrics=performance_metrics or {},
            comparison=comparison,
            status=status,
            alert_reference=alert_reference,
            alert_state=alert_state,
            evidence_scope=EVIDENCE_SCOPE,
            claim_boundaries=dict(CLAIM_BOUNDARIES),
        )
        self.session.add(observation)
        self.session.commit()
        self.session.refresh(observation)
        return observation

    def list_for_model(self, model_id: str) -> list[DriftObservation]:
        return list(
            self.session.scalars(
                select(DriftObservation)
                .where(DriftObservation.model_id == model_id)
                .order_by(DriftObservation.observed_at, DriftObservation.id)
            )
        )


def serialize_observation(observation: DriftObservation) -> dict[str, Any]:
    claims = observation.claim_boundaries
    return {
        "id": observation.id,
        "model_id": observation.model_id,
        "dataset_id": observation.dataset_id,
        "reference_dataset_id": observation.reference_dataset_id,
        "observed_at": observation.observed_at.isoformat(),
        "input_quality": observation.input_quality,
        "feature_distributions": observation.feature_distributions,
        "target_distribution": observation.target_distribution,
        "performance_metrics": observation.performance_metrics,
        "comparison": observation.comparison,
        "status": observation.status,
        "alert_reference": observation.alert_reference,
        "alert_state": observation.alert_state,
        "evidence_scope": observation.evidence_scope,
        "claim_boundaries": claims,
        "claims_distinct": not any(claims.values()),
    }


__all__ = [
    "CLAIM_BOUNDARIES",
    "EVIDENCE_SCOPE",
    "DriftMonitoringService",
    "DriftObservation",
    "compare_baseline",
    "serialize_observation",
]
