"""Small, dependency-free observability primitives for the API.

The module is intentionally opt-in: applications can add ``ObservabilityMiddleware``
and expose health/readiness handlers without changing their existing routes.
Telemetry is kept local and bounded by the caller; no SaaS collector is required.
"""

from __future__ import annotations

import json
import logging
import re
import threading
import time
from collections import defaultdict
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

from starlette.types import ASGIApp, Message, Receive, Scope, Send

_SENSITIVE_NAME = re.compile(
    r"(?:authorization|password|passwd|secret|token|api[_-]?key|cookie|set-cookie|credential|access[_-]?token|refresh[_-]?token)",
    re.IGNORECASE,
)
_MAX_ID_LENGTH = 128


def _safe_id(value: str | None) -> str:
    """Accept useful caller IDs while preventing unbounded log/header values."""
    if (
        not value
        or len(value) > _MAX_ID_LENGTH
        or any(ord(char) < 32 for char in value)
    ):
        return str(uuid4())
    return value


def redact(value: Any, *, replacement: str = "[REDACTED]") -> Any:
    """Recursively redact sensitive mapping keys and common secret strings."""
    if isinstance(value, Mapping):
        return {
            str(key): replacement
            if _SENSITIVE_NAME.search(str(key))
            else redact(item, replacement=replacement)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [redact(item, replacement=replacement) for item in value]
    if isinstance(value, tuple):
        return tuple(redact(item, replacement=replacement) for item in value)
    if isinstance(value, str) and _SENSITIVE_NAME.search(value):
        return replacement
    return value


class StructuredFormatter(logging.Formatter):
    """Emit one JSON object per record and never serialize raw exception text."""

    def format(self, record: logging.LogRecord) -> str:
        event = {
            "timestamp": datetime.now(UTC).isoformat(),
            "level": record.levelname.lower(),
            "logger": record.name,
            "event": getattr(record, "event", record.getMessage()),
            "message": record.getMessage(),
        }
        for key in (
            "correlation_id",
            "trace_id",
            "endpoint",
            "method",
            "status_code",
            "duration_ms",
            "workflow",
            "result",
        ):
            if hasattr(record, key):
                event[key] = getattr(record, key)
        extra = getattr(record, "fields", None)
        if isinstance(extra, Mapping):
            event["fields"] = redact(extra)
        return json.dumps(
            redact(event), ensure_ascii=True, separators=(",", ":"), default=str
        )


def configure_structured_logging(
    logger: logging.Logger | None = None, *, level: int = logging.INFO
) -> logging.Logger:
    """Configure a local JSON stream handler, idempotently for application startup."""
    target = logger or logging.getLogger("deeppharma")
    target.setLevel(level)
    if not any(
        getattr(handler, "_deeppharma_structured", False) for handler in target.handlers
    ):
        handler = logging.StreamHandler()
        handler.setFormatter(StructuredFormatter())
        handler._deeppharma_structured = True  # type: ignore[attr-defined]
        target.addHandler(handler)
    return target


@dataclass
class _EndpointStats:
    requests: int = 0
    errors: int = 0
    total_duration_ms: float = 0.0
    status_codes: dict[str, int] = field(default_factory=lambda: defaultdict(int))


class MetricsRegistry:
    """Thread-safe in-process counters suitable for health checks and scraping."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._endpoints: dict[tuple[str, str], _EndpointStats] = {}
        self._workflows: dict[str, int] = defaultdict(int)

    def observe_endpoint(
        self, method: str, endpoint: str, status_code: int, duration_ms: float
    ) -> None:
        key = (method.upper(), endpoint)
        with self._lock:
            stats = self._endpoints.setdefault(key, _EndpointStats())
            stats.requests += 1
            stats.errors += int(status_code >= 500)
            stats.total_duration_ms += max(0.0, duration_ms)
            stats.status_codes[str(status_code)] += 1

    def observe_workflow(self, workflow: str, *, count: int = 1) -> None:
        if not workflow:
            raise ValueError("workflow must not be empty")
        with self._lock:
            self._workflows[workflow] += count

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            return {
                "endpoints": {
                    f"{method} {endpoint}": {
                        "requests": stats.requests,
                        "errors": stats.errors,
                        "average_duration_ms": round(
                            stats.total_duration_ms / stats.requests, 3
                        ),
                        "status_codes": dict(stats.status_codes),
                    }
                    for (method, endpoint), stats in self._endpoints.items()
                },
                "workflows": dict(self._workflows),
            }


@dataclass(frozen=True)
class CheckResult:
    name: str
    ok: bool
    detail: str = "ok"


class HealthChecks:
    """Evaluable liveness/readiness checks with explicit dependency semantics."""

    def __init__(self) -> None:
        self._checks: dict[str, Callable[[], Any]] = {}

    def register(self, name: str, check: Callable[[], Any]) -> None:
        if not name or not callable(check):
            raise ValueError("check name and callable are required")
        self._checks[name] = check

    def evaluate(self, *, readiness: bool = False) -> dict[str, Any]:
        results: list[CheckResult] = []
        if readiness:
            for name, check in self._checks.items():
                try:
                    result = check()
                    ok = result is True or (
                        isinstance(result, Mapping) and result.get("ok") is True
                    )
                    detail = "ok" if ok else str(result)
                except Exception:
                    ok, detail = False, "check failed"
                results.append(CheckResult(name, ok, detail))
        healthy = all(result.ok for result in results)
        return {
            "status": "ok" if healthy else "not_ready",
            "checks": {
                result.name: {"ok": result.ok, "detail": result.detail}
                for result in results
            },
        }

    def health(self) -> dict[str, Any]:
        return {"status": "ok"}

    def readiness(self) -> dict[str, Any]:
        return self.evaluate(readiness=True)


class ObservabilityMiddleware:
    """ASGI middleware adding IDs, response headers, request metrics and redacted logs."""

    def __init__(
        self,
        app: ASGIApp,
        *,
        metrics: MetricsRegistry | None = None,
        logger: logging.Logger | None = None,
    ) -> None:
        self.app = app
        self.metrics = metrics or MetricsRegistry()
        self.logger = logger or configure_structured_logging()

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        headers = {
            key.decode("latin-1"): value.decode("latin-1")
            for key, value in scope.get("headers", [])
        }
        correlation_id = _safe_id(headers.get("x-correlation-id"))
        trace_id = _safe_id(headers.get("x-trace-id") or correlation_id)
        scope.setdefault("state", {})["correlation_id"] = correlation_id
        scope["state"]["trace_id"] = trace_id
        status_code = 500
        started = time.perf_counter()

        async def send_with_headers(message: Message) -> None:
            nonlocal status_code
            if message["type"] == "http.response.start":
                status_code = int(message["status"])
                response_headers = list(message.get("headers", []))
                response_headers.extend(
                    (
                        (b"x-correlation-id", correlation_id.encode()),
                        (b"x-trace-id", trace_id.encode()),
                    )
                )
                message = {**message, "headers": response_headers}
            await send(message)

        try:
            await self.app(scope, receive, send_with_headers)
        finally:
            duration_ms = (time.perf_counter() - started) * 1000
            endpoint = scope.get("path", "unknown")
            self.metrics.observe_endpoint(
                scope.get("method", "UNKNOWN"), endpoint, status_code, duration_ms
            )
            self.logger.info(
                "request completed",
                extra={
                    "event": "http.request.completed",
                    "correlation_id": correlation_id,
                    "trace_id": trace_id,
                    "endpoint": endpoint,
                    "method": scope.get("method", "UNKNOWN"),
                    "status_code": status_code,
                    "duration_ms": round(duration_ms, 3),
                },
            )


def health_payload(checks: HealthChecks) -> dict[str, Any]:
    """Return the liveness payload for a framework route."""
    return checks.health()


def readiness_payload(checks: HealthChecks) -> tuple[dict[str, Any], int]:
    """Return readiness JSON and HTTP status without coupling to FastAPI."""
    payload = checks.readiness()
    return payload, (200 if payload["status"] == "ok" else 503)
