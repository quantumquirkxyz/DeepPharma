"""Local, auditable model registry service.

The module deliberately exposes services instead of HTTP routes so existing API
composition remains unchanged. Records contain metadata and immutable digests;
model bytes are owned by the caller's artifact store.

Every lifecycle change is approval-gated by the transition table, appended as a
hash-linked audit event and never edited or deleted in place.
"""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any
from uuid import uuid4

from sqlalchemy import JSON, DateTime, Index, String, UniqueConstraint, event, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from .database import Base


# Registry tables share the application's metadata so Alembic and test fixtures
# discover one coherent schema. The service remains independent from HTTP layers.
class RegistryBase(DeclarativeBase):
    """Typed registry base sharing the application's Alembic metadata."""

    metadata = Base.metadata


def create_schema(engine) -> None:
    RegistryBase.metadata.create_all(engine)


class ModelRegistryError(ValueError):
    """A deterministic, caller-actionable registry error."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


class ModelState(StrEnum):
    """Lifecycle states; values mirror ``ExperimentState``."""

    TRAINED = "ENTRENADO"
    EVALUATED = "EVALUADO"
    APPROVED = "APROBADO"
    RETIRED = "RETIRADO"


_ALLOWED_TRANSITIONS = {
    ModelState.TRAINED: {ModelState.EVALUATED},
    ModelState.EVALUATED: {ModelState.APPROVED, ModelState.RETIRED},
    ModelState.APPROVED: {ModelState.RETIRED},
    ModelState.RETIRED: set(),
}

# Every model retains its dataset, configuration, seed,
# metrics and limitations before it can be evaluated or approved.
REQUIRED_MODEL_CARD_FIELDS = (
    "dataset_hash",
    "schema_version",
    "configuration_hash",
    "seed",
    "metrics",
    "limitations",
)


def _is_sha256(value: Any) -> bool:
    return (
        isinstance(value, str)
        and len(value) == 64
        and all(char in "0123456789abcdef" for char in value.lower())
    )


def _validate_model_card(model_card: dict[str, Any]) -> None:
    missing = [field for field in REQUIRED_MODEL_CARD_FIELDS if field not in model_card]
    if missing:
        raise ModelRegistryError(
            "MODEL_CARD_INCOMPLETE",
            f"model_card missing required evidence: {', '.join(missing)}",
        )
    for field in ("dataset_hash", "configuration_hash"):
        if not _is_sha256(model_card[field]):
            raise ModelRegistryError(
                "INVALID_MODEL_CARD", f"{field} must be a SHA-256 hex digest"
            )
    if (
        not isinstance(model_card["schema_version"], str)
        or not model_card["schema_version"].strip()
    ):
        raise ModelRegistryError(
            "INVALID_MODEL_CARD", "schema_version must be a non-empty string"
        )
    seed = model_card["seed"]
    if not isinstance(seed, int) or isinstance(seed, bool) or seed < 0:
        raise ModelRegistryError(
            "INVALID_MODEL_CARD", "seed must be a non-negative integer"
        )
    if not isinstance(model_card["metrics"], dict) or not model_card["metrics"]:
        raise ModelRegistryError("INVALID_MODEL_CARD", "metrics must be non-empty")
    limitations = model_card["limitations"]
    if (
        not isinstance(limitations, list)
        or not limitations
        or not all(isinstance(item, str) and item.strip() for item in limitations)
    ):
        raise ModelRegistryError(
            "INVALID_MODEL_CARD", "limitations must be a non-empty list of strings"
        )


def canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"))


def digest_bytes(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


class RegisteredModel(RegistryBase):
    __tablename__ = "registered_models"
    __table_args__ = (
        UniqueConstraint("name", "version", name="uq_registered_model_name_version"),
        Index("ix_registered_models_state", "state"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    version: Mapped[str] = mapped_column(String(120), nullable=False)
    digest: Mapped[str] = mapped_column(String(64), nullable=False)
    state: Mapped[str] = mapped_column(
        String(20), nullable=False, default=ModelState.TRAINED.value
    )
    owner: Mapped[str] = mapped_column(String(120), nullable=False)
    model_card: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    baseline: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    kill_switch_enabled: Mapped[bool] = mapped_column(nullable=False, default=False)
    event_chain_head: Mapped[str | None] = mapped_column(String(64), nullable=True)
    event_count: Mapped[int] = mapped_column(nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )


class ModelRegistryEvent(RegistryBase):
    __tablename__ = "model_registry_events"
    __table_args__ = (
        Index("ix_model_registry_events_model_time", "model_id", "created_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    model_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    action: Mapped[str] = mapped_column(String(40), nullable=False)
    actor: Mapped[str] = mapped_column(String(120), nullable=False)
    reason: Mapped[str] = mapped_column(String(500), nullable=False)
    scope: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    outcome: Mapped[str] = mapped_column(String(40), nullable=False)
    trace_id: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    previous_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    event_hash: Mapped[str] = mapped_column(String(64), nullable=False)


@event.listens_for(ModelRegistryEvent, "before_update")
def _registry_event_before_update(
    mapper, connection, target: ModelRegistryEvent
) -> None:
    raise ValueError("ModelRegistryEvent es append-only; no se puede modificar")


@event.listens_for(ModelRegistryEvent, "before_delete")
def _registry_event_before_delete(
    mapper, connection, target: ModelRegistryEvent
) -> None:
    raise ValueError("ModelRegistryEvent es append-only; no se puede eliminar")


def _event_hash(payload: dict[str, Any]) -> str:
    return hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest()


def _canonical_timestamp(value: datetime) -> str:
    """Hash timestamps identically across SQLite (naive) and PostgreSQL (aware)."""

    if value.tzinfo is not None:
        value = value.astimezone(UTC).replace(tzinfo=None)
    return value.isoformat()


def _model_payload(model: RegisteredModel) -> dict[str, Any]:
    return {
        "id": model.id,
        "name": model.name,
        "version": model.version,
        "digest": model.digest,
        "state": model.state,
        "owner": model.owner,
        "model_card": model.model_card,
        "baseline": model.baseline,
        "kill_switch_enabled": model.kill_switch_enabled,
        "event_chain_head": model.event_chain_head,
        "event_count": model.event_count,
        "created_at": model.created_at.isoformat(),
        "updated_at": model.updated_at.isoformat(),
    }


def _require(value: str, *, code: str, message: str) -> str:
    if not value or not value.strip():
        raise ModelRegistryError(code, message)
    return value.strip()


class ModelRegistryService:
    """Port for local model lifecycle operations and auditable containment."""

    def __init__(self, session: Session, clock=None):
        self.session = session
        self.clock = clock or (lambda: datetime.now(UTC))

    def register_candidate(
        self,
        *,
        name: str,
        version: str,
        digest: str,
        owner: str,
        model_card: dict[str, Any],
        trace_id: str,
        baseline: dict[str, Any] | None = None,
        reason: str = "candidate_registered",
    ) -> RegisteredModel:
        normalized = digest.lower()
        if not _is_sha256(normalized):
            raise ModelRegistryError(
                "INVALID_DIGEST", "digest must be a SHA-256 hex digest"
            )
        _validate_model_card(model_card)
        name = _require(name, code="INVALID_MODEL", message="name is required")
        version = _require(version, code="INVALID_MODEL", message="version is required")
        owner = _require(owner, code="INVALID_MODEL", message="owner is required")
        trace_id = _require(
            trace_id, code="TRACE_ID_REQUIRED", message="traceId is required"
        )
        if self.session.scalar(
            select(RegisteredModel).where(
                RegisteredModel.name == name, RegisteredModel.version == version
            )
        ):
            raise ModelRegistryError(
                "DUPLICATE_MODEL_VERSION", "model version already registered"
            )
        now = self.clock()
        model = RegisteredModel(
            id=str(uuid4()),
            name=name,
            version=version,
            digest=normalized,
            state=ModelState.TRAINED.value,
            owner=owner,
            model_card=model_card,
            baseline=baseline or {},
            kill_switch_enabled=False,
            created_at=now,
            updated_at=now,
        )
        self.session.add(model)
        self.session.flush()
        self._event(model, "register", owner, reason, {}, "recorded", trace_id)
        self.session.commit()
        self.session.refresh(model)
        return model

    def get(self, model_id: str) -> RegisteredModel:
        model = self.session.get(RegisteredModel, model_id)
        if model is None:
            raise ModelRegistryError("MODEL_NOT_FOUND", "model not found")
        return model

    def transition(
        self,
        model_id: str,
        target: ModelState | str,
        *,
        actor: str,
        reason: str,
        trace_id: str,
        approval_ref: str | None = None,
        approval_evidence: dict[str, Any] | None = None,
    ) -> RegisteredModel:
        model = self.get(model_id)
        target = ModelState(target)
        current = ModelState(model.state)
        if target not in _ALLOWED_TRANSITIONS[current]:
            raise ModelRegistryError(
                "INVALID_TRANSITION",
                f"invalid model transition: {current.value} -> {target.value}",
            )
        actor = _require(actor, code="ACTOR_REQUIRED", message="actor is required")
        reason = _require(reason, code="REASON_REQUIRED", message="reason is required")
        trace_id = _require(
            trace_id, code="TRACE_ID_REQUIRED", message="traceId is required"
        )
        scope: dict[str, Any] = {"from": current.value, "to": target.value}
        if target is ModelState.APPROVED:
            approval_ref = _require(
                approval_ref or "",
                code="APPROVAL_REQUIRED",
                message="approving a model requires an approval reference",
            )
            scope["approval_ref"] = approval_ref
            if not isinstance(approval_evidence, dict):
                raise ModelRegistryError(
                    "APPROVAL_EVIDENCE_REQUIRED",
                    "approving a model requires approval evidence",
                )
            for field in ("baseline_comparison", "temporal_validation"):
                value = approval_evidence.get(field)
                if not isinstance(value, str):
                    raise ModelRegistryError(
                        "APPROVAL_EVIDENCE_REQUIRED",
                        f"approving a model requires {field} evidence",
                    )
                scope[field] = _require(
                    value,
                    code="APPROVAL_EVIDENCE_REQUIRED",
                    message=f"approving a model requires {field} evidence",
                )
        model.state = target.value
        model.updated_at = self.clock()
        self._event(model, "state_change", actor, reason, scope, "applied", trace_id)
        self.session.commit()
        self.session.refresh(model)
        return model

    def set_kill_switch(
        self,
        model_id: str,
        *,
        enabled: bool,
        actor: str,
        reason: str,
        trace_id: str,
        scope: dict[str, Any] | None = None,
    ) -> RegisteredModel:
        actor = _require(actor, code="ACTOR_REQUIRED", message="actor is required")
        reason = _require(reason, code="REASON_REQUIRED", message="reason is required")
        trace_id = _require(
            trace_id, code="TRACE_ID_REQUIRED", message="traceId is required"
        )
        model = self.get(model_id)
        model.kill_switch_enabled = enabled
        model.updated_at = self.clock()
        self._event(
            model,
            "kill_switch",
            actor,
            reason,
            scope or {},
            "disabled" if enabled else "recovered",
            trace_id,
        )
        self.session.commit()
        self.session.refresh(model)
        return model

    def is_operational(self, model_id: str) -> bool:
        """Only an approved model without an active kill switch may infer."""

        model = self.get(model_id)
        return (
            ModelState(model.state) is ModelState.APPROVED
            and not model.kill_switch_enabled
        )

    def history(self, model_id: str) -> list[ModelRegistryEvent]:
        self.get(model_id)
        return list(
            self.session.scalars(
                select(ModelRegistryEvent)
                .where(ModelRegistryEvent.model_id == model_id)
                .order_by(ModelRegistryEvent.id)
            )
        )

    def verify_history(self, model_id: str) -> bool:
        """Verify links, the persisted tail hash and the event count.

        Anchoring the tail detects deletion of the newest event, which a
        forward-only hash walk cannot see.
        """

        model = self.get(model_id)
        events = self.history(model_id)
        previous = None
        for entry in events:
            payload = {
                "model_id": entry.model_id,
                "action": entry.action,
                "actor": entry.actor,
                "reason": entry.reason,
                "scope": entry.scope,
                "outcome": entry.outcome,
                "trace_id": entry.trace_id,
                "created_at": _canonical_timestamp(entry.created_at),
                "previous_hash": entry.previous_hash,
            }
            if entry.previous_hash != previous or entry.event_hash != _event_hash(
                payload
            ):
                return False
            previous = entry.event_hash
        return model.event_chain_head == previous and model.event_count == len(events)

    def _event(
        self,
        model: RegisteredModel,
        action: str,
        actor: str,
        reason: str,
        scope: dict[str, Any],
        outcome: str,
        trace_id: str,
    ) -> ModelRegistryEvent:
        previous = self.session.scalar(
            select(ModelRegistryEvent.event_hash)
            .where(ModelRegistryEvent.model_id == model.id)
            .order_by(ModelRegistryEvent.id.desc())
        )
        now = self.clock()
        payload = {
            "model_id": model.id,
            "action": action,
            "actor": actor,
            "reason": reason,
            "scope": scope,
            "outcome": outcome,
            "trace_id": trace_id,
            "created_at": _canonical_timestamp(now),
            "previous_hash": previous,
        }
        event = ModelRegistryEvent(
            model_id=model.id,
            action=action,
            actor=actor,
            reason=reason,
            scope=scope,
            outcome=outcome,
            trace_id=trace_id,
            created_at=now,
            previous_hash=previous,
            event_hash=_event_hash(payload),
        )
        self.session.add(event)
        model.event_chain_head = event.event_hash
        model.event_count = (model.event_count or 0) + 1
        return event


def serialize_model(model: RegisteredModel) -> dict[str, Any]:
    return _model_payload(model)


__all__ = [
    "ModelRegistryError",
    "ModelRegistryEvent",
    "ModelRegistryService",
    "ModelState",
    "RegisteredModel",
    "canonical_json",
    "create_schema",
    "digest_bytes",
    "serialize_model",
]
