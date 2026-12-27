"""Security hardening for issue #69: secret redaction, deny-by-default access,
and append-only access-denied recording."""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime

import jwt
from fastapi.responses import JSONResponse
from jwt.exceptions import InvalidTokenError
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from .auth import ALGORITHM, SECRET_KEY

# Canonical redacted placeholder used in every security-facing output.
REDACTED = "[REDACTED]"

# Field names (case-insensitive) that must never appear verbatim in logs,
# errors, reports or responses.
SECRET_FIELD_NAMES = frozenset(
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

_SENSITIVE_RE = re.compile(
    "|".join(re.escape(name) for name in SECRET_FIELD_NAMES), re.IGNORECASE
)

# Paths considered public (no authentication required). Everything else is
# Denied by default per the scoped authorization decision (ADR-006).
PUBLIC_PATH_PREFIXES = frozenset(
    {
        "/health",
        "/health/readiness",
        "/ready",
        "/api/v1/health",
        "/token",
        "/api/v1/token",
        "/openapi.json",
        "/docs",
        "/redoc",
        "/public/",
        "/static/",
    }
)


def _is_secret_field(name: str) -> bool:
    return bool(_SENSITIVE_RE.fullmatch(name))


def redact_secrets(value: object) -> object:
    """Recursively replace secret-bearing values with ``REDACTED``.

    Dict keys are preserved; only the *values* of secret fields are masked.
    Non-secret scalars, lists and nested structures pass through unchanged.
    """

    if isinstance(value, dict):
        return {
            str(key): REDACTED if _is_secret_field(key) else redact_secrets(item)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [redact_secrets(item) for item in value]
    if isinstance(value, tuple):
        return tuple(redact_secrets(item) for item in value)
    return value


@dataclass(frozen=True, slots=True)
class AccessDeniedEvent:
    actor: str | None
    path: str
    method: str
    reason: str
    trace_id: str | None
    occurred_at: str = field(default_factory=lambda: datetime.now(UTC).isoformat())


class AccessDeniedRecorder:
    """Append-only recorder of denied access attempts.

    Events are recorded as they occur and must not be silently mutated or
    deleted outside of explicit test cleanup.
    """

    def __init__(self, session_factory: Callable[[], Session] | None = None) -> None:
        self._events: list[AccessDeniedEvent] = []
        self._session_factory = session_factory

    def record(
        self,
        actor: str | None,
        path: str,
        method: str,
        reason: str,
        trace_id: str | None = None,
    ) -> AccessDeniedEvent:
        event = AccessDeniedEvent(
            actor=actor,
            path=path,
            method=method,
            reason=reason,
            trace_id=trace_id,
        )
        self._events.append(event)
        if self._session_factory is not None:
            self._persist(event)
        return event

    def _persist(self, event: AccessDeniedEvent) -> None:
        # Recording the denial must not turn an authentication failure into a
        # server error. The in-memory event remains available if persistence is
        # temporarily unavailable.
        from .models import AccessDeniedAudit

        session: Session | None = None
        try:
            session_factory = self._session_factory
            if session_factory is None:
                return
            session = session_factory()
            session.add(
                AccessDeniedAudit(
                    actor=event.actor,
                    path=event.path,
                    method=event.method,
                    reason=event.reason,
                    trace_id=event.trace_id,
                    occurred_at=datetime.fromisoformat(event.occurred_at),
                )
            )
            session.commit()
        except SQLAlchemyError:
            if session is not None:
                session.rollback()
        finally:
            if session is not None:
                session.close()

    @property
    def events(self) -> list[AccessDeniedEvent]:
        return list(self._events)

    def __len__(self) -> int:
        return len(self._events)


def _headers_dict(scope) -> dict[str, str]:
    return {
        key.decode("latin-1").lower(): value.decode("latin-1")
        for key, value in scope.get("headers", [])
    }


class SecurityHardeningMiddleware:
    """ASGI middleware that enforces deny-by-default on non-public paths.

    Missing or invalid bearer credentials on a protected path are rejected
    with a redacted ``401`` before any data access. Every denial is recorded
    through the supplied recorder. Public paths and valid bearer tokens pass
    through unchanged.
    """

    def __init__(
        self,
        app,
        *,
        recorder: AccessDeniedRecorder | None = None,
        observer=None,
        public_paths: frozenset[str] | None = None,
    ) -> None:
        self.app = app
        self.recorder = recorder if recorder is not None else AccessDeniedRecorder()
        self.observer = observer
        self.public_paths = public_paths or PUBLIC_PATH_PREFIXES

    @property
    def recorder_accessor(self) -> AccessDeniedRecorder:
        return self.recorder

    def _is_public_path(self, path: str) -> bool:
        return any(
            path == public_path
            or (public_path.endswith("/") and path.startswith(public_path))
            or (
                public_path in {"/docs", "/redoc"}
                and path.startswith(public_path + "/")
            )
            for public_path in self.public_paths
        )

    def _extract_actor(self, headers: dict[str, str]) -> str | None:
        auth = headers.get("authorization")
        if not auth or not auth.lower().startswith("bearer "):
            return None
        token = auth.split(" ", 1)[1].strip()
        if not token:
            return None
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        except InvalidTokenError:
            return None
        username = payload.get("sub")
        return username if isinstance(username, str) and username else None

    def _denied_response(self, trace_id: str | None) -> JSONResponse:
        return JSONResponse(
            status_code=401,
            content={
                "code": "AUTHENTICATION_REQUIRED",
                "message": "Credenciales inválidas",
                "details": [],
                "traceId": trace_id,
            },
        )

    async def __call__(self, scope, receive, send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        headers = _headers_dict(scope)
        path = scope.get("path", "/")
        method = scope.get("method", "GET")
        trace_id = headers.get("x-trace-id")

        # CORS preflight requests carry no credentials and are not data access;
        # the actual request is authenticated separately.
        if method == "OPTIONS":
            await self.app(scope, receive, send)
            return

        if self._is_public_path(path):
            await self.app(scope, receive, send)
            return

        actor = self._extract_actor(headers)
        if actor is None:
            self.recorder.record(
                actor=None,
                path=path,
                method=scope.get("method", "GET"),
                reason="missing_or_invalid_token",
                trace_id=trace_id,
            )
            if self.observer is not None:
                self.observer.record(
                    event_type="auth.denied",
                    actor=None,
                    path=path,
                    outcome="denied",
                    trace_id=trace_id,
                    details={"reason": "missing_or_invalid_token"},
                )
            response = self._denied_response(trace_id)
            await response(scope, receive, send)
            return

        await self.app(scope, receive, send)
