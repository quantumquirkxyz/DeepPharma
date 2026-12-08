"""Security observability for issue #69.

Records redacted security-relevant events (auth denials, rate limits, secret
redactions, access-denied recordings) with actor, path, outcome, traceId and
timestamp. Recorded details are redacted so restricted values never surface in
logs, reports or exports. Events support querying by traceId or outcome.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

from .security_hardening import REDACTED

# Field names whose values must be redacted in observed event details.
OBSERVABLE_SECRET_FIELDS = frozenset(
    {
        "password",
        "hashed_password",
        "secret",
        "api_key",
        "apikey",
        "access_key",
        "secret_key",
        "signing_key",
        "private_key",
        "token",
        "authorization",
        "session_token",
        "refresh_token",
        "credential",
    }
)


def _is_observable_secret(name: str) -> bool:
    return str(name).lower() in OBSERVABLE_SECRET_FIELDS


def redact_event_details(details: dict[str, Any]) -> dict[str, Any]:
    """Return a copy of ``details`` with secret-bearing values redacted."""

    return {
        str(key): REDACTED if _is_observable_secret(key) else value
        for key, value in details.items()
    }


@dataclass(frozen=True, slots=True)
class SecurityEvent:
    event_type: str
    actor: str | None
    path: str
    outcome: str
    trace_id: str | None
    timestamp: str = field(default_factory=lambda: datetime.now(UTC).isoformat())
    details: dict[str, Any] = field(default_factory=dict)


class SecurityObserver:
    """Sink for redacted security events with query and export."""

    def __init__(self) -> None:
        self._events: list[SecurityEvent] = []

    def record(
        self,
        *,
        event_type: str,
        actor: str | None,
        path: str,
        outcome: str,
        trace_id: str | None = None,
        details: dict[str, Any] | None = None,
    ) -> SecurityEvent:
        event = SecurityEvent(
            event_type=event_type,
            actor=actor,
            path=path,
            outcome=outcome,
            trace_id=trace_id,
            details=redact_event_details(details or {}),
        )
        self._events.append(event)
        return event

    @property
    def events(self) -> list[SecurityEvent]:
        return list(self._events)

    def __len__(self) -> int:
        return len(self._events)

    def by_trace_id(self, trace_id: str) -> list[SecurityEvent]:
        return [event for event in self._events if event.trace_id == trace_id]

    def by_outcome(self, outcome: str) -> list[SecurityEvent]:
        return [event for event in self._events if event.outcome == outcome]

    def by_actor(self, actor: str | None) -> list[SecurityEvent]:
        return [event for event in self._events if event.actor == actor]

    def export(self) -> list[dict[str, Any]]:
        """Return a redacted, JSON-serializable view of all recorded events."""

        return [
            {
                "eventType": event.event_type,
                "actor": event.actor,
                "path": event.path,
                "outcome": event.outcome,
                "traceId": event.trace_id,
                "timestamp": event.timestamp,
                "details": event.details,
            }
            for event in self._events
        ]
