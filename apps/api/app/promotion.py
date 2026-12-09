"""Append-only promotion audit for issue #69.

Records promotion, enable, disable and rollback actions with actor, reason,
scope, outcome, timestamp and traceId. Events are append-only: mutation or
deletion is rejected. Each event carries an integrity hash chained to the
previous event so the sequence can be verified.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from datetime import UTC, datetime


@dataclass(frozen=True, slots=True)
class PromotionEvent:
    actor: str
    action: str
    scope: str
    outcome: str
    trace_id: str
    timestamp: str = field(default_factory=lambda: datetime.now(UTC).isoformat())
    reason: str | None = None
    previous_hash: str | None = None
    integrity_hash: str | None = None


def _event_payload(event: PromotionEvent) -> str:
    return "|".join(
        "" if getattr(event, name) is None else str(getattr(event, name))
        for name in (
            "actor",
            "action",
            "scope",
            "outcome",
            "trace_id",
            "reason",
            "timestamp",
            "previous_hash",
        )
    )


def calculate_promotion_event_hash(event: PromotionEvent) -> str:
    return hashlib.sha256(_event_payload(event).encode("utf-8")).hexdigest()


def _append_event(
    recorder: PromotionAuditRecorder,
    *,
    actor: str,
    action: str,
    scope: str,
    outcome: str,
    trace_id: str,
    reason: str | None = None,
) -> PromotionEvent:
    """Append one promotion event to ``recorder`` and return it."""
    return recorder.append_event(
        actor=actor,
        action=action,
        scope=scope,
        outcome=outcome,
        trace_id=trace_id,
        reason=reason,
    )


class PromotionAuditRecorder:
    """Append-only recorder for promotion actions."""

    def __init__(self) -> None:
        self._events: list[PromotionEvent] = []
        self._previous_hash: str | None = None

    def append_event(
        self,
        *,
        actor: str,
        action: str,
        scope: str,
        outcome: str,
        trace_id: str,
        reason: str | None = None,
    ) -> PromotionEvent:
        event = PromotionEvent(
            actor=actor,
            action=action,
            scope=scope,
            outcome=outcome,
            trace_id=trace_id,
            reason=reason,
            previous_hash=self._previous_hash,
        )
        event = PromotionEvent(
            actor=event.actor,
            action=event.action,
            scope=event.scope,
            outcome=event.outcome,
            trace_id=event.trace_id,
            reason=event.reason,
            timestamp=event.timestamp,
            previous_hash=event.previous_hash,
            integrity_hash=calculate_promotion_event_hash(event),
        )
        self._events.append(event)
        self._previous_hash = event.integrity_hash
        return event

    @property
    def events(self) -> list[PromotionEvent]:
        return list(self._events)

    def __len__(self) -> int:
        return len(self._events)

    def verify_chain(self) -> bool:
        previous_hash: str | None = None
        for event in self._events:
            if event.previous_hash != previous_hash:
                return False
            if event.integrity_hash != calculate_promotion_event_hash(event):
                return False
            previous_hash = event.integrity_hash
        return True

    def clear(self) -> None:
        raise RuntimeError("PromotionAuditRecorder is append-only; cannot clear")
