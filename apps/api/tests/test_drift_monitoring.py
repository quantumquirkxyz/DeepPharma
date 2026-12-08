from datetime import UTC, datetime

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.drift_monitoring import (
    CLAIM_BOUNDARIES,
    DriftMonitoringService,
    compare_baseline,
    serialize_observation,
)
from app.model_registry import (
    ModelRegistryService,
    create_schema,
    digest_bytes,
)


@pytest.fixture()
def session():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    create_schema(engine)
    db = sessionmaker(bind=engine)()
    try:
        yield db
    finally:
        db.close()
        engine.dispose()


def register(registry: ModelRegistryService):
    return registry.register_candidate(
        name="stock-risk",
        version="1",
        digest=digest_bytes(b"artifact"),
        owner="engineer",
        model_card={
            "dataset_hash": digest_bytes(b"dataset"),
            "schema_version": "inventory-1",
            "configuration_hash": digest_bytes(b"config"),
            "seed": 42,
            "metrics": {"precision": 0.9},
            "limitations": ["synthetic evaluation"],
        },
        trace_id="trace-register",
        baseline={"accuracy": 0.9},
    )


def test_drift_comparison_is_deterministic_and_records_reference(session):
    comparison = compare_baseline(
        {"accuracy": 0.9}, {"accuracy": 0.84}, {"accuracy": 0.05}
    )
    assert comparison["drift_detected"] is True
    assert comparison["drifted_metrics"] == ["accuracy"]

    registry = ModelRegistryService(session)
    model = register(registry)
    monitor = DriftMonitoringService(
        session, clock=lambda: datetime(2026, 1, 2, tzinfo=UTC)
    )
    observation = monitor.record(
        model_id=model.id,
        dataset_id="runtime-1",
        reference_dataset_id="reference-1",
        input_quality={"completeness": 1.0},
        feature_distributions={"stock": {"mean": 2}},
        target_distribution={"at_risk": 0.2},
        performance_metrics={"by_partition": {"north": {"accuracy": 0.8}}},
        observed_metrics={"accuracy": 0.7},
        thresholds={"accuracy": 0.1},
    )
    assert observation.status == "drifted"
    assert observation.reference_dataset_id == "reference-1"
    assert observation.alert_state == "pending_handoff"
    assert observation.alert_reference is None
    assert monitor.list_for_model(model.id)[0].id == observation.id


def test_drift_evidence_keeps_claims_distinct_from_availability_and_validity(session):
    registry = ModelRegistryService(session)
    model = register(registry)
    monitor = DriftMonitoringService(session)

    observation = monitor.record(
        model_id=model.id,
        dataset_id="runtime-1",
        reference_dataset_id="reference-1",
        input_quality={"completeness": 1.0},
        feature_distributions={"stock": {"mean": 2}},
        observed_metrics={"accuracy": 0.9},
        thresholds={"accuracy": 0.1},
    )
    assert observation.status == "stable"
    assert observation.alert_state == "not_required"
    assert observation.evidence_scope == "local-synthetic-academic"
    assert observation.claim_boundaries == CLAIM_BOUNDARIES
    assert observation.claim_boundaries["production_availability"] is False
    assert observation.claim_boundaries["clinical_validity"] is False

    payload = serialize_observation(observation)
    assert payload["claims_distinct"] is True


def test_drift_links_a_degradation_alert_when_supplied(session):
    registry = ModelRegistryService(session)
    model = register(registry)
    monitor = DriftMonitoringService(session)
    observation = monitor.record(
        model_id=model.id,
        dataset_id="runtime-1",
        reference_dataset_id="reference-1",
        input_quality={"completeness": 1.0},
        feature_distributions={"stock": {"mean": 2}},
        observed_metrics={"accuracy": 0.7},
        thresholds={"accuracy": 0.1},
        alert_reference="alert-123",
    )
    assert observation.status == "drifted"
    assert observation.alert_state == "linked"
    payload = serialize_observation(observation)
    assert payload["alert_reference"] == "alert-123"
    assert payload["alert_state"] == "linked"


def test_drift_rejects_unknown_model_and_missing_reference(session):
    monitor = DriftMonitoringService(session)
    with pytest.raises(ValueError, match="model not found"):
        monitor.record(
            model_id="missing",
            dataset_id="runtime-1",
            reference_dataset_id="reference-1",
            input_quality={},
            feature_distributions={},
        )
