"""Local, auditable model registry service.

The module deliberately exposes services instead of HTTP routes so existing API
composition remains unchanged.  Records contain metadata and immutable digests;
model bytes are owned by the caller's artifact store.
"""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any
from uuid import uuid4

from sqlalchemy import JSON, DateTime, Index, String, UniqueConstraint, select
from sqlalchemy.orm import Mapped, Session, mapped_column

from .database import Base

# Registry tables share the application's metadata so Alembic and test fixtures
# discover one coherent schema. The service remains independent from HTTP layers.
RegistryBase = Base


def create_schema(engine) -> None:
    RegistryBase.metadata.create_all(engine)


class ModelState(StrEnum):
    CANDIDATE = "candidate"
    APPROVED = "approved"
    ENABLED = "enabled"
    RETIRED = "retired"
    ROLLED_BACK = "rolled_back"


_ALLOWED_TRANSITIONS = {
    ModelState.CANDIDATE: {ModelState.APPROVED, ModelState.RETIRED},
    ModelState.APPROVED: {
        ModelState.ENABLED,
        ModelState.RETIRED,
        ModelState.ROLLED_BACK,
    },
    ModelState.ENABLED: {ModelState.RETIRED, ModelState.ROLLED_BACK},
    ModelState.RETIRED: set(),
    ModelState.ROLLED_BACK: set(),
}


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
        String(20), nullable=False, default=ModelState.CANDIDATE.value
    )
    owner: Mapped[str] = mapped_column(String(120), nullable=False)
    model_card: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    baseline: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    kill_switch_enabled: Mapped[bool] = mapped_column(nullable=False, default=False)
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
    created_at: Mapped[str] = mapped_column(String(40), nullable=False)
    previous_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    event_hash: Mapped[str] = mapped_column(String(64), nullable=False)


def _event_hash(payload: dict[str, Any]) -> str:
    return hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest()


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
        "created_at": model.created_at.isoformat(),
        "updated_at": model.updated_at.isoformat(),
    }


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
        baseline: dict[str, Any] | None = None,
        reason: str = "candidate_registered",
    ) -> RegisteredModel:
        if len(digest) != 64 or any(
            char not in "0123456789abcdef" for char in digest.lower()
        ):
            raise ValueError(
                "digest must be a lowercase or uppercase SHA-256 hex digest"
            )
        if not model_card:
            raise ValueError("model_card is required")
        if self.session.scalar(
            select(RegisteredModel).where(
                RegisteredModel.name == name, RegisteredModel.version == version
            )
        ):
            raise ValueError("model version already registered")
        now = self.clock()
        model = RegisteredModel(
            id=str(uuid4()),
            name=name,
            version=version,
            digest=digest.lower(),
            state=ModelState.CANDIDATE.value,
            owner=owner,
            model_card=model_card,
            baseline=baseline or {},
            kill_switch_enabled=False,
            created_at=now,
            updated_at=now,
        )
        self.session.add(model)
        self.session.flush()
        self._event(model, "register", owner, reason, {}, "recorded")
        self.session.commit()
        self.session.refresh(model)
        return model

    def get(self, model_id: str) -> RegisteredModel:
        model = self.session.get(RegisteredModel, model_id)
        if model is None:
            raise KeyError("model not found")
        return model

    def transition(
        self, model_id: str, target: ModelState | str, *, actor: str, reason: str
    ) -> RegisteredModel:
        model = self.get(model_id)
        target = ModelState(target)
        current = ModelState(model.state)
        if target not in _ALLOWED_TRANSITIONS[current]:
            raise ValueError(
                f"invalid model transition: {current.value} -> {target.value}"
            )
        if target is ModelState.ENABLED and model.kill_switch_enabled:
            raise ValueError("kill-switch is enabled")
        model.state = target.value
        model.updated_at = self.clock()
        self._event(
            model,
            "state_change",
            actor,
            reason,
            {"from": current.value, "to": target.value},
            "applied",
        )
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
        scope: dict[str, Any] | None = None,
    ) -> RegisteredModel:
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
        )
        self.session.commit()
        self.session.refresh(model)
        return model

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
        previous = None
        for event in self.history(model_id):
            payload = {
                "model_id": event.model_id,
                "action": event.action,
                "actor": event.actor,
                "reason": event.reason,
                "scope": event.scope,
                "outcome": event.outcome,
                "created_at": event.created_at,
                "previous_hash": event.previous_hash,
            }
            if event.previous_hash != previous or event.event_hash != _event_hash(
                payload
            ):
                return False
            previous = event.event_hash
        return True

    def _event(
        self,
        model: RegisteredModel,
        action: str,
        actor: str,
        reason: str,
        scope: dict[str, Any],
        outcome: str,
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
            "created_at": now.isoformat(),
            "previous_hash": previous,
        }
        event = ModelRegistryEvent(**payload, event_hash=_event_hash(payload))
        self.session.add(event)
        return event


def serialize_model(model: RegisteredModel) -> dict[str, Any]:
    return _model_payload(model)
