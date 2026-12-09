"""Security observability fixtures for issue #69."""

from __future__ import annotations

from app.observability import (
    SecurityEvent,
    SecurityObserver,
    redact_event_details,
)
from app.security_hardening import REDACTED


def test_security_event_records_required_fields():
    event = SecurityEvent(
        event_type="auth.denied",
        actor="user.1",
        path="/api/v1/inventory",
        outcome="denied",
        trace_id="trace-obs-1",
    )
    assert event.event_type == "auth.denied"
    assert event.actor == "user.1"
    assert event.path == "/api/v1/inventory"
    assert event.outcome == "denied"
    assert event.trace_id == "trace-obs-1"
    assert event.timestamp


def test_observer_records_redacted_event():
    observer = SecurityObserver()
    observer.record(
        event_type="auth.denied",
        actor="user.1",
        path="/api/v1/inventory",
        outcome="denied",
        trace_id="trace-obs-2",
        details={"password": "super-secret", "api_key": "sk-123", "note": "public"},
    )
    assert len(observer) == 1
    event = observer.events[0]
    assert event.event_type == "auth.denied"
    assert event.details["password"] == REDACTED
    assert event.details["api_key"] == REDACTED
    assert event.details["note"] == "public"


def test_redact_event_details_removes_secrets():
    details = redact_event_details(
        {"username": "ana", "secret_key": "hidden", "token": "t1", "public": "yes"}
    )
    assert details["username"] == "ana"
    assert details["secret_key"] == REDACTED
    assert details["token"] == REDACTED
    assert details["public"] == "yes"


def test_observer_query_by_trace_id():
    observer = SecurityObserver()
    observer.record(
        event_type="auth.denied",
        actor="u1",
        path="/p",
        outcome="denied",
        trace_id="trace-a",
        details={},
    )
    observer.record(
        event_type="auth.ok",
        actor="u1",
        path="/p",
        outcome="ok",
        trace_id="trace-b",
        details={},
    )
    assert len(observer.by_trace_id("trace-a")) == 1
    assert observer.by_trace_id("trace-a")[0].event_type == "auth.denied"
    assert observer.by_trace_id("trace-missing") == []


def test_observer_query_by_outcome():
    observer = SecurityObserver()
    observer.record(
        event_type="auth.denied",
        actor="u1",
        path="/p",
        outcome="denied",
        trace_id="t1",
        details={},
    )
    observer.record(
        event_type="auth.ok",
        actor="u1",
        path="/p",
        outcome="ok",
        trace_id="t2",
        details={},
    )
    denied = [e for e in observer.by_outcome("denied")]
    assert len(denied) == 1
    assert denied[0].outcome == "denied"


def test_observer_export_is_redacted():
    observer = SecurityObserver()
    observer.record(
        event_type="auth.denied",
        actor="u1",
        path="/p",
        outcome="denied",
        trace_id="t1",
        details={"password": "secret"},
    )
    export = observer.export()
    assert len(export) == 1
    assert "secret" not in str(export)
    assert REDACTED in str(export)
