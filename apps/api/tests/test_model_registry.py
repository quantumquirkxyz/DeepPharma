import itertools
from datetime import UTC, datetime

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.model_registry import (
    ModelRegistryError,
    ModelRegistryService,
    ModelState,
    create_schema,
    digest_bytes,
    serialize_model,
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


def register(registry: ModelRegistryService, **overrides):
    payload = {
        "name": "stock-risk",
        "version": "1",
        "digest": digest_bytes(b"artifact"),
        "owner": "engineer",
        "model_card": {"limitations": ["synthetic evaluation"]},
        "baseline": {"accuracy": 0.9},
    }
    payload.update(overrides)
    return registry.register_candidate(**payload)


def test_registry_lifecycle_is_approval_gated_and_hash_linked(session):
    registry = ModelRegistryService(
        session, clock=lambda: datetime(2026, 1, 1, tzinfo=UTC)
    )
    model = register(registry)
    assert model.state == ModelState.CANDIDATE

    registry.transition(
        model.id,
        ModelState.APPROVED,
        actor="reviewer",
        reason="criteria met",
        approval_ref="approval-2026-001",
    )
    registry.transition(
        model.id, ModelState.ENABLED, actor="admin", reason="operational review"
    )
    registry.transition(
        model.id, ModelState.ROLLED_BACK, actor="admin", reason="drift alert"
    )

    assert registry.get(model.id).state == ModelState.ROLLED_BACK
    history = registry.history(model.id)
    assert len(history) == 4
    assert history[0].previous_hash is None
    for previous, current in itertools.pairwise(history):
        assert current.previous_hash == previous.event_hash
    assert registry.verify_history(model.id) is True
    approval = history[1]
    assert approval.outcome == "applied"
    assert approval.scope["approval_ref"] == "approval-2026-001"


def test_approval_requires_an_explicit_approval_reference(session):
    registry = ModelRegistryService(session)
    model = register(registry)
    with pytest.raises(ModelRegistryError) as error:
        registry.transition(
            model.id, ModelState.APPROVED, actor="reviewer", reason="looks fine"
        )
    assert error.value.code == "APPROVAL_REQUIRED"
    assert registry.get(model.id).state == ModelState.CANDIDATE
    assert len(registry.history(model.id)) == 1


def test_registry_rejects_invalid_transition_duplicate_and_bad_digest(session):
    registry = ModelRegistryService(session)
    model = register(registry)
    with pytest.raises(ModelRegistryError) as error:
        registry.transition(
            model.id, ModelState.ENABLED, actor="e", reason="skip review"
        )
    assert error.value.code == "INVALID_TRANSITION"
    with pytest.raises(ModelRegistryError) as error:
        register(registry)
    assert error.value.code == "DUPLICATE_MODEL_VERSION"
    with pytest.raises(ModelRegistryError) as error:
        register(registry, name="other", version="2", digest="not-a-digest")
    assert error.value.code == "INVALID_DIGEST"


def test_kill_switch_blocks_enable_then_recovers(session):
    registry = ModelRegistryService(session)
    model = register(registry)
    registry.set_kill_switch(
        model.id,
        enabled=True,
        actor="admin",
        reason="incident",
        scope={"service": "inference"},
    )
    registry.transition(
        model.id,
        ModelState.APPROVED,
        actor="reviewer",
        reason="reviewed",
        approval_ref="approval-1",
    )
    with pytest.raises(ModelRegistryError) as error:
        registry.transition(
            model.id, ModelState.ENABLED, actor="admin", reason="enable"
        )
    assert error.value.code == "KILL_SWITCH_ENABLED"
    registry.set_kill_switch(
        model.id, enabled=False, actor="admin", reason="incident resolved"
    )
    assert (
        registry.transition(
            model.id, ModelState.ENABLED, actor="admin", reason="enable"
        ).state
        == ModelState.ENABLED
    )


def test_registry_events_are_append_only_and_tampering_is_detected(session):
    registry = ModelRegistryService(session)
    model = register(registry)
    event_record = registry.history(model.id)[0]

    event_record.reason = "rewritten"
    with pytest.raises(ValueError, match="append-only"):
        session.commit()
    session.rollback()

    session.execute(
        text(
            "UPDATE model_registry_events SET reason = 'rewritten' "
            "WHERE model_id = :model_id"
        ),
        {"model_id": model.id},
    )
    session.commit()
    assert registry.verify_history(model.id) is False


def test_serialize_model_keeps_identity_and_state(session):
    registry = ModelRegistryService(session)
    model = register(registry)
    payload = serialize_model(registry.get(model.id))
    assert payload["id"] == model.id
    assert payload["state"] == ModelState.CANDIDATE
    assert payload["digest"] == digest_bytes(b"artifact")
