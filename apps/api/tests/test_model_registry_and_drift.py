from datetime import UTC, datetime

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.drift_monitoring import DriftMonitoringService, compare_baseline
from app.model_registry import (
    ModelRegistryService,
    ModelState,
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


def test_registry_lifecycle_digest_and_audit_chain(session):
    registry = ModelRegistryService(
        session, clock=lambda: datetime(2026, 1, 1, tzinfo=UTC)
    )
    model = registry.register_candidate(
        name="stock-risk",
        version="1",
        digest=digest_bytes(b"artifact"),
        owner="engineer",
        model_card={"limitations": ["synthetic evaluation"]},
        baseline={"accuracy": 0.9},
    )
    assert model.state == ModelState.CANDIDATE
    registry.transition(
        model.id, ModelState.APPROVED, actor="reviewer", reason="criteria met"
    )
    registry.transition(
        model.id, ModelState.ENABLED, actor="admin", reason="operational review"
    )
    registry.transition(
        model.id, ModelState.ROLLED_BACK, actor="admin", reason="drift alert"
    )
    assert registry.get(model.id).state == ModelState.ROLLED_BACK
    assert registry.verify_history(model.id)
    assert len(registry.history(model.id)) == 4


def test_registry_rejects_invalid_transition_and_duplicate(session):
    registry = ModelRegistryService(session)
    digest = digest_bytes(b"artifact")
    model = registry.register_candidate(
        name="m", version="1", digest=digest, owner="e", model_card={"purpose": "test"}
    )
    with pytest.raises(ValueError, match="invalid model transition"):
        registry.transition(
            model.id, ModelState.ENABLED, actor="e", reason="skip review"
        )
    with pytest.raises(ValueError, match="already registered"):
        registry.register_candidate(
            name="m",
            version="1",
            digest=digest,
            owner="e",
            model_card={"purpose": "test"},
        )


def test_kill_switch_blocks_enable_then_recovers(session):
    registry = ModelRegistryService(session)
    model = registry.register_candidate(
        name="m",
        version="1",
        digest=digest_bytes(b"a"),
        owner="e",
        model_card={"purpose": "test"},
    )
    registry.set_kill_switch(
        model.id,
        enabled=True,
        actor="admin",
        reason="incident",
        scope={"service": "inference"},
    )
    registry.transition(model.id, ModelState.APPROVED, actor="r", reason="reviewed")
    with pytest.raises(ValueError, match="kill-switch"):
        registry.transition(
            model.id, ModelState.ENABLED, actor="admin", reason="enable"
        )
    registry.set_kill_switch(
        model.id, enabled=False, actor="admin", reason="incident resolved"
    )
    assert (
        registry.transition(
            model.id, ModelState.ENABLED, actor="admin", reason="enable"
        ).state
        == ModelState.ENABLED
    )


def test_drift_comparison_is_deterministic_and_records_reference(session):
    assert (
        compare_baseline({"accuracy": 0.9}, {"accuracy": 0.84}, {"accuracy": 0.05})[
            "drift_detected"
        ]
        is True
    )
    registry = ModelRegistryService(session)
    model = registry.register_candidate(
        name="m",
        version="1",
        digest=digest_bytes(b"a"),
        owner="e",
        model_card={"purpose": "test"},
        baseline={"accuracy": 0.9},
    )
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
    assert monitor.list_for_model(model.id)[0].id == observation.id
