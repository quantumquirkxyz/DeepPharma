import io
import json
import logging

from fastapi import FastAPI, Request
from fastapi.testclient import TestClient

from app.observability import (
    HealthChecks,
    MetricsRegistry,
    ObservabilityMiddleware,
    StructuredFormatter,
    health_payload,
    readiness_payload,
    redact,
)


def test_redact_removes_sensitive_nested_values_without_mutating_input():
    payload = {"username": "alice", "password": "secret", "nested": {"api_key": "key"}}

    redacted = redact(payload)

    assert redacted == {
        "username": "alice",
        "password": "[REDACTED]",
        "nested": {"api_key": "[REDACTED]"},
    }
    assert payload["password"] == "secret"


def test_structured_formatter_is_json_and_redacts_fields():
    stream = io.StringIO()
    handler = logging.StreamHandler(stream)
    handler.setFormatter(StructuredFormatter())
    logger = logging.getLogger("observability-test-formatter")
    logger.handlers.clear()
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)

    logger.info(
        "workflow completed",
        extra={
            "event": "workflow.completed",
            "workflow": "dataset-validation",
            "fields": {"token": "do-not-log"},
        },
    )

    record = json.loads(stream.getvalue())
    assert record["event"] == "workflow.completed"
    assert record["workflow"] == "dataset-validation"
    assert record["fields"]["token"] == "[REDACTED]"
    assert "do-not-log" not in stream.getvalue()


def test_metrics_registry_tracks_endpoint_status_latency_and_workflows():
    metrics = MetricsRegistry()
    metrics.observe_endpoint("get", "/health", 200, 3.5)
    metrics.observe_endpoint("GET", "/health", 503, 6.5)
    metrics.observe_workflow("dataset-validation", count=2)

    assert metrics.snapshot() == {
        "endpoints": {
            "GET /health": {
                "requests": 2,
                "errors": 1,
                "average_duration_ms": 5.0,
                "status_codes": {"200": 1, "503": 1},
            }
        },
        "workflows": {"dataset-validation": 2},
    }


def test_health_and_readiness_are_evaluable_and_hide_check_exceptions():
    checks = HealthChecks()
    checks.register("database", lambda: True)
    checks.register("worker", lambda: {"ok": False, "detail": "internal detail"})
    checks.register("broken", lambda: 1 / 0)

    assert health_payload(checks) == {"status": "ok"}
    payload, status = readiness_payload(checks)
    assert status == 503
    assert payload["status"] == "not_ready"
    assert payload["checks"]["database"]["ok"] is True
    assert payload["checks"]["worker"]["ok"] is False
    assert payload["checks"]["broken"] == {"ok": False, "detail": "check failed"}


def test_middleware_propagates_ids_adds_headers_logs_and_records_metrics():
    app = FastAPI()
    metrics = MetricsRegistry()
    stream = io.StringIO()
    logger = logging.getLogger("observability-test-middleware")
    logger.handlers.clear()
    handler = logging.StreamHandler(stream)
    handler.setFormatter(StructuredFormatter())
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    app.add_middleware(ObservabilityMiddleware, metrics=metrics, logger=logger)

    @app.get("/probe")
    def probe(request: Request):
        return {
            "correlation_id": request.scope["state"]["correlation_id"],
            "trace_id": request.scope["state"]["trace_id"],
        }

    client = TestClient(app)
    response = client.get(
        "/probe", headers={"X-Correlation-Id": "corr-123", "X-Trace-Id": "trace-456"}
    )

    assert response.status_code == 200
    assert response.headers["x-correlation-id"] == "corr-123"
    assert response.headers["x-trace-id"] == "trace-456"
    assert response.json() == {"correlation_id": "corr-123", "trace_id": "trace-456"}
    snapshot = metrics.snapshot()
    assert snapshot["endpoints"]["GET /probe"]["requests"] == 1
    assert json.loads(stream.getvalue())["event"] == "http.request.completed"


def test_middleware_generates_bounded_ids_when_headers_are_invalid():
    app = FastAPI()
    app.add_middleware(
        ObservabilityMiddleware,
        logger=logging.getLogger("observability-test-generated"),
    )

    @app.get("/")
    def root():
        return {"ok": True}

    response = TestClient(app).get("/", headers={"X-Trace-Id": "x" * 129})

    assert response.status_code == 200
    assert len(response.headers["x-trace-id"]) == 36
    assert len(response.headers["x-correlation-id"]) == 36
