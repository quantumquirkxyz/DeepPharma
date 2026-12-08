import itertools
from datetime import datetime

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.ml_pipeline import ExperimentState
from app.model_registry import (
    REQUIRED_MODEL_CARD_FIELDS,
    ModelRegistryError,
    ModelRegistryService,
    ModelState,
    create_schema,
    digest_bytes,
    serialize_model,
)

APPROVAL_EVIDENCE = {
    "baseline_comparison": "report://evaluation/baseline-vs-candidate",
    "temporal_validation": "report://evaluation/temporal-holdout",
}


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


def model_card(**overrides):
    payload = {
        "dataset_hash": digest_bytes(b"dataset"),
        "schema_version": "inventory-1",
        "configuration_hash": digest_bytes(b"config"),
        "seed": 42,
        "metrics": {"precision": 0.9},
        "limitations": ["synthetic evaluation"],
    }
    payload.update(overrides)
    return payload


def register(registry: ModelRegistryService, **overrides):
    payload = {
        "name": "stock-risk",
        "version": "1",
        "digest": digest_bytes(b"artifact"),
        "owner": "engineer",
        "model_card": model_card(),
        "trace_id": "trace-register",
        "baseline": {"accuracy": 0.9},
    }
    payload.update(overrides)
    return registry.register_candidate(**payload)


def test_lifecycle_follows_adr_009_and_is_hash_linked(session):
    registry = ModelRegistryService(session)
    model = register(registry)
    assert model.state == ModelState.TRAINED

    registry.transition(
        model.id,
        ModelState.EVALUATED,
        actor="reviewer",
        reason="evaluation complete",
        trace_id="trace-evaluate",
    )
    registry.transition(
        model.id,
        ModelState.APPROVED,
        actor="reviewer",
        reason="criteria met",
        trace_id="trace-approve",
        approval_ref="approval-2026-001",
        approval_evidence=APPROVAL_EVIDENCE,
    )
    registry.transition(
        model.id,
        ModelState.RETIRED,
        actor="admin",
        reason="replaced by v2",
        trace_id="trace-retire",
    )

    assert registry.get(model.id).state == ModelState.RETIRED
    history = registry.history(model.id)
    assert len(history) == 4
    assert history[0].previous_hash is None
    for previous, current in itertools.pairwise(history):
        assert current.previous_hash == previous.event_hash
    assert registry.verify_history(model.id) is True
    assert history[0].trace_id == "trace-register"
    assert history[2].trace_id == "trace-approve"
    assert isinstance(history[0].created_at, datetime)
    approval = history[2]
    assert approval.outcome == "applied"
    assert approval.scope["approval_ref"] == "approval-2026-001"
    assert (
        approval.scope["baseline_comparison"]
        == APPROVAL_EVIDENCE["baseline_comparison"]
    )
    assert (
        approval.scope["temporal_validation"]
        == APPROVAL_EVIDENCE["temporal_validation"]
    )


def test_lifecycle_vocabulary_matches_experiment_lifecycle():
    assert ModelState.TRAINED.value == ExperimentState.TRAINED.value
    assert ModelState.EVALUATED.value == ExperimentState.EVALUATED.value
    assert ModelState.APPROVED.value == ExperimentState.APPROVED.value
    assert ModelState.RETIRED.value == ExperimentState.RETIRED.value


def test_approval_requires_evaluation_and_an_approval_reference(session):
    registry = ModelRegistryService(session)
    model = register(registry)
    with pytest.raises(ModelRegistryError) as error:
        registry.transition(
            model.id,
            ModelState.APPROVED,
            actor="reviewer",
            reason="looks fine",
            trace_id="trace-approve",
        )
    assert error.value.code == "INVALID_TRANSITION"

    registry.transition(
        model.id,
        ModelState.EVALUATED,
        actor="reviewer",
        reason="evaluated",
        trace_id="trace-evaluate",
    )
    with pytest.raises(ModelRegistryError) as error:
        registry.transition(
            model.id,
            ModelState.APPROVED,
            actor="reviewer",
            reason="looks fine",
            trace_id="trace-approve",
        )
    assert error.value.code == "APPROVAL_REQUIRED"

    with pytest.raises(ModelRegistryError) as error:
        registry.transition(
            model.id,
            ModelState.APPROVED,
            actor="reviewer",
            reason="looks fine",
            trace_id="trace-approve",
            approval_ref="approval-1",
        )
    assert error.value.code == "APPROVAL_EVIDENCE_REQUIRED"

    for field in ("baseline_comparison", "temporal_validation"):
        for value in ("   ", None, 42):
            with pytest.raises(ModelRegistryError) as error:
                registry.transition(
                    model.id,
                    ModelState.APPROVED,
                    actor="reviewer",
                    reason="looks fine",
                    trace_id="trace-approve",
                    approval_ref="approval-1",
                    approval_evidence={**APPROVAL_EVIDENCE, field: value},
                )
            assert error.value.code == "APPROVAL_EVIDENCE_REQUIRED"
            assert field in error.value.message

    assert registry.get(model.id).state == ModelState.EVALUATED
    assert len(registry.history(model.id)) == 2


def test_registry_rejects_invalid_transition_duplicate_and_bad_digest(session):
    registry = ModelRegistryService(session)
    model = register(registry)
    with pytest.raises(ModelRegistryError) as error:
        registry.transition(
            model.id,
            ModelState.RETIRED,
            actor="e",
            reason="skip",
            trace_id="trace-skip",
        )
    assert error.value.code == "INVALID_TRANSITION"
    with pytest.raises(ModelRegistryError) as error:
        register(registry)
    assert error.value.code == "DUPLICATE_MODEL_VERSION"
    with pytest.raises(ModelRegistryError) as error:
        register(registry, name="other", version="2", digest="not-a-digest")
    assert error.value.code == "INVALID_DIGEST"


@pytest.mark.parametrize("field", REQUIRED_MODEL_CARD_FIELDS)
def test_registry_requires_every_model_evidence_field(session, field):
    registry = ModelRegistryService(session)
    card = model_card()
    card.pop(field)
    with pytest.raises(ModelRegistryError) as error:
        register(registry, model_card=card)
    assert error.value.code == "MODEL_CARD_INCOMPLETE"
    assert field in error.value.message


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("dataset_hash", "not-a-digest"),
        ("configuration_hash", "not-a-digest"),
        ("schema_version", "   "),
        ("seed", -1),
        ("metrics", {}),
        ("limitations", []),
    ],
)
def test_registry_rejects_malformed_model_evidence(session, field, value):
    registry = ModelRegistryService(session)
    with pytest.raises(ModelRegistryError) as error:
        register(registry, model_card=model_card(**{field: value}))
    assert error.value.code == "INVALID_MODEL_CARD"


def test_kill_switch_blocks_operational_use_then_recovers(session):
    registry = ModelRegistryService(session)
    model = register(registry)
    registry.transition(
        model.id,
        ModelState.EVALUATED,
        actor="r",
        reason="evaluated",
        trace_id="trace-evaluate",
    )
    registry.transition(
        model.id,
        ModelState.APPROVED,
        actor="r",
        reason="approved",
        trace_id="trace-approve",
        approval_ref="approval-1",
        approval_evidence=APPROVAL_EVIDENCE,
    )
    assert registry.is_operational(model.id) is True

    registry.set_kill_switch(
        model.id,
        enabled=True,
        actor="admin",
        reason="incident",
        trace_id="trace-kill",
        scope={"service": "inference"},
    )
    assert registry.is_operational(model.id) is False
    registry.set_kill_switch(
        model.id,
        enabled=False,
        actor="admin",
        reason="incident resolved",
        trace_id="trace-recover",
    )
    assert registry.is_operational(model.id) is True


def test_kill_switch_requires_actor_reason_and_trace_id(session):
    registry = ModelRegistryService(session)
    model = register(registry)
    with pytest.raises(ModelRegistryError) as error:
        registry.set_kill_switch(
            model.id, enabled=True, actor="  ", reason="x", trace_id="t"
        )
    assert error.value.code == "ACTOR_REQUIRED"
    with pytest.raises(ModelRegistryError) as error:
        registry.set_kill_switch(
            model.id, enabled=True, actor="a", reason=" ", trace_id="t"
        )
    assert error.value.code == "REASON_REQUIRED"
    with pytest.raises(ModelRegistryError) as error:
        registry.set_kill_switch(
            model.id, enabled=True, actor="a", reason="x", trace_id=" "
        )
    assert error.value.code == "TRACE_ID_REQUIRED"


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


def test_deleting_the_newest_event_breaks_the_anchor(session):
    registry = ModelRegistryService(session)
    model = register(registry)
    assert registry.verify_history(model.id) is True

    session.execute(
        text(
            "DELETE FROM model_registry_events WHERE model_id = :model_id "
            "AND id = (SELECT MAX(id) FROM model_registry_events "
            "WHERE model_id = :model_id)"
        ),
        {"model_id": model.id},
    )
    session.commit()
    assert registry.verify_history(model.id) is False


def test_serialize_model_keeps_identity_state_and_anchor(session):
    registry = ModelRegistryService(session)
    model = register(registry)
    payload = serialize_model(registry.get(model.id))
    assert payload["id"] == model.id
    assert payload["state"] == ModelState.TRAINED
    assert payload["digest"] == digest_bytes(b"artifact")
    assert payload["event_count"] == 1
    assert payload["event_chain_head"] is not None
