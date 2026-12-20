"""Security hardening fixtures for issue #69: redaction, deny-by-default, access-denied recording."""

from __future__ import annotations

import os

os.environ.setdefault("SECRET_KEY", "test-only-key-with-at-least-32-bytes")

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.auth import create_access_token
from app.models import AccessDeniedAudit
from app.observability import SecurityObserver
from app.security_hardening import (
    REDACTED,
    AccessDeniedRecorder,
    SecurityHardeningMiddleware,
    redact_secrets,
)


def _app_with_middleware(recorder):
    test_app = FastAPI()
    test_app.add_middleware(SecurityHardeningMiddleware, recorder=recorder)

    @test_app.get("/public/health")
    def public_health():
        return {"status": "ok"}

    @test_app.get("/protected/inventory")
    def protected_inventory():
        return {"medicamentos": 5}

    return test_app


def test_redact_secrets_removes_restricted_values():
    payload = {
        "username": "ana",
        "password": "super-secret",
        "hashed_password": "abc123",
        "api_key": "sk-123456",
        "note": "public info",
        "nested": {"secret_key": "hidden", "safe": "visible"},
        "list": [{"token": "t1"}, "plain"],
    }
    out = redact_secrets(payload)
    assert out["username"] == "ana"
    assert out["password"] == REDACTED
    assert out["hashed_password"] == REDACTED
    assert out["api_key"] == REDACTED
    assert out["note"] == "public info"
    assert out["nested"]["secret_key"] == REDACTED
    assert out["nested"]["safe"] == "visible"
    assert out["list"][0]["token"] == REDACTED
    assert out["list"][1] == "plain"


def test_redact_secrets_is_case_insensitive():
    assert redact_secrets({"PASSWORD": "x"}) == {"PASSWORD": REDACTED}
    assert redact_secrets({"SECRET": "x"}) == {"SECRET": REDACTED}
    assert redact_secrets({"API_KEY": "x"}) == {"API_KEY": REDACTED}


def test_redact_secrets_leaves_non_secrets_intact():
    assert redact_secrets({"nombre": "Medicamento", "stock": 10}) == {
        "nombre": "Medicamento",
        "stock": 10,
    }


def test_access_denied_recorder_records_event():
    recorder = AccessDeniedRecorder()
    recorder.record(
        "user.1", "/api/v1/inventory", "GET", "missing token", trace_id="trace-1"
    )
    assert len(recorder) == 1
    event = recorder.events[0]
    assert event.actor == "user.1"
    assert event.path == "/api/v1/inventory"
    assert event.method == "GET"
    assert event.reason == "missing token"
    assert event.trace_id == "trace-1"
    assert event.occurred_at


def test_access_denied_recorder_is_append_only():
    recorder = AccessDeniedRecorder()
    recorder.record(None, "/x", "GET", "a")
    recorder.record(None, "/x", "GET", "a")
    assert len(recorder) == 2
    # ``events`` returns a copy; mutating it must not affect the internal log.
    copy = recorder.events
    copy.clear()
    assert len(recorder) == 2
    assert len(recorder.events) == 2
    with pytest.raises(AttributeError):
        recorder.events[0].reason = "changed"


def test_access_denied_recorder_persists_and_keeps_in_memory_accessor():
    engine = create_engine("sqlite://")
    from app.database import Base

    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine)
    recorder = AccessDeniedRecorder(session_factory=sessions)

    event = recorder.record(
        None, "/protected/inventory", "GET", "missing_or_invalid_token", "trace-1"
    )

    persisted = sessions().query(AccessDeniedAudit).one()
    assert persisted.path == event.path
    assert persisted.reason == event.reason
    assert persisted.trace_id == event.trace_id
    assert len(recorder.events) == 1


def test_persisted_access_denied_events_are_append_only():
    engine = create_engine("sqlite://")
    from app.database import Base

    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine)
    recorder = AccessDeniedRecorder(session_factory=sessions)
    recorder.record(None, "/protected/inventory", "GET", "missing_token")

    session = sessions()
    event = session.query(AccessDeniedAudit).one()
    event.reason = "changed"
    with pytest.raises(ValueError, match="append-only"):
        session.commit()
    session.rollback()
    with pytest.raises(ValueError, match="append-only"):
        session.delete(event)
        session.commit()
    session.close()


def test_persisted_access_denied_events_reject_bulk_mutations():
    engine = create_engine("sqlite://")
    from app.database import Base

    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine)
    recorder = AccessDeniedRecorder(session_factory=sessions)
    recorder.record(None, "/protected/inventory", "GET", "missing_token")

    session = sessions()
    with pytest.raises(ValueError, match="append-only"):
        session.query(AccessDeniedAudit).update({"reason": "changed"})
    session.rollback()
    with pytest.raises(ValueError, match="append-only"):
        session.query(AccessDeniedAudit).delete()
    session.rollback()
    assert session.query(AccessDeniedAudit).count() == 1
    session.close()


def test_security_middleware_denies_missing_token():
    recorder = AccessDeniedRecorder()
    client = TestClient(_app_with_middleware(recorder))
    response = client.get("/protected/inventory")
    assert response.status_code == 401
    body = response.json()
    assert body["code"] == "AUTHENTICATION_REQUIRED"
    assert "super-secret" not in response.text
    assert len(recorder) == 1
    assert recorder.events[0].reason == "missing_or_invalid_token"
    assert recorder.events[0].path == "/protected/inventory"


def test_security_middleware_allows_public_path_without_token():
    recorder = AccessDeniedRecorder()
    client = TestClient(_app_with_middleware(recorder))
    response = client.get("/public/health")
    assert response.status_code == 200
    assert len(recorder) == 0


def test_security_middleware_does_not_treat_public_prefix_lookalikes_as_public():
    recorder = AccessDeniedRecorder()
    client = TestClient(_app_with_middleware(recorder))
    response = client.get("/publicity/health")
    assert response.status_code == 401
    assert len(recorder) == 1


def test_security_middleware_allows_bearer_token():
    recorder = AccessDeniedRecorder()
    client = TestClient(_app_with_middleware(recorder))
    response = client.get(
        "/protected/inventory",
        headers={"Authorization": "Bearer " + create_access_token("user", [])},
    )
    assert response.status_code == 200
    assert len(recorder) == 0


def test_security_middleware_rejects_invalid_bearer_token():
    recorder = AccessDeniedRecorder()
    client = TestClient(_app_with_middleware(recorder))
    response = client.get(
        "/protected/inventory",
        headers={"Authorization": "Bearer not-a-jwt"},
    )
    assert response.status_code == 401
    assert len(recorder) == 1


def test_security_middleware_records_observability_event():
    recorder = AccessDeniedRecorder()
    observer = SecurityObserver()
    test_app = _app_with_middleware(recorder)
    test_app.user_middleware.clear()
    test_app.add_middleware(
        SecurityHardeningMiddleware, recorder=recorder, observer=observer
    )
    response = TestClient(test_app).get(
        "/protected/inventory", headers={"X-Trace-Id": "trace-denied"}
    )
    assert response.status_code == 401
    assert len(observer.by_trace_id("trace-denied")) == 1


def test_error_response_is_redacted():
    recorder = AccessDeniedRecorder()
    client = TestClient(_app_with_middleware(recorder))
    response = client.get("/protected/inventory")
    assert "sk-123456" not in response.text
    assert "super-secret" not in response.text
