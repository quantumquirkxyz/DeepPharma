"""Opt-in security controls for DeepPharma API integration.

This module intentionally has no import-time dependency on ``app.main`` or
``app.auth``. Applications can instantiate the validator, stores and
middleware here and wire them into a FastAPI app without changing existing
routes. Defaults preserve legacy tokens (issuer/audience/jti are optional).

The in-memory stores are development/test controls only. Production deployments
should provide a shared revocation store and a distributed rate limiter.
"""

from __future__ import annotations

import hashlib
import hmac
import logging
import os
import threading
import time
from collections import defaultdict, deque
from collections.abc import Callable, Iterable, Mapping, MutableMapping
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

import jwt
from fastapi import HTTPException, Request, Security
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt.exceptions import InvalidTokenError
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class SecurityHardeningSettings:
    """Configuration for token validation, rate limiting and safe logging."""

    secret_key: str
    algorithm: str = "HS256"
    issuer: str | None = None
    audience: str | None = None
    require_jti: bool = False
    clock_skew_seconds: int = 0
    login_path: str = "/token"
    api_prefixes: tuple[str, ...] = ("/api/",)
    login_rate_limit: int = 5
    login_rate_window_seconds: int = 60
    api_rate_limit: int = 120
    api_rate_window_seconds: int = 60
    excluded_paths: tuple[str, ...] = ("/health", "/docs", "/openapi.json", "/redoc")

    @classmethod
    def from_env(cls, secret_key: str | None = None) -> SecurityHardeningSettings:
        """Build opt-in settings from environment variables.

        ``SECURITY_ISSUER`` and ``SECURITY_AUDIENCE`` activate their respective
        PyJWT checks. ``SECURITY_REQUIRE_JTI`` is false by default so existing
        tokens remain valid until deployments opt into JTI enforcement.
        """

        def integer(name: str, default: int, *, allow_zero: bool = False) -> int:
            value = os.getenv(name)
            if value is None:
                return default
            parsed = int(value)
            if parsed < 0 or (parsed == 0 and not allow_zero):
                requirement = "non-negative" if allow_zero else "positive"
                raise ValueError(f"{name} must be {requirement}")
            return parsed

        key = secret_key if secret_key is not None else os.getenv("SECRET_KEY", "")
        return cls(
            secret_key=key,
            issuer=os.getenv("SECURITY_ISSUER") or None,
            audience=os.getenv("SECURITY_AUDIENCE") or None,
            require_jti=os.getenv("SECURITY_REQUIRE_JTI", "false").lower()
            in {"1", "true", "yes"},
            clock_skew_seconds=integer(
                "SECURITY_CLOCK_SKEW_SECONDS", 0, allow_zero=True
            ),
            login_rate_limit=integer("SECURITY_LOGIN_RATE_LIMIT", 5),
            login_rate_window_seconds=integer("SECURITY_LOGIN_RATE_WINDOW_SECONDS", 60),
            api_rate_limit=integer("SECURITY_API_RATE_LIMIT", 120),
            api_rate_window_seconds=integer("SECURITY_API_RATE_WINDOW_SECONDS", 60),
        )


def _utc_timestamp(value: Any) -> float | None:
    if isinstance(value, datetime):
        return value.timestamp()
    if isinstance(value, (int, float)):
        return float(value)
    return None


class InMemoryTokenRevocationStore:
    """Thread-safe, expiring JTI revocation store for development."""

    def __init__(self, clock: Callable[[], float] = time.time) -> None:
        self._clock = clock
        self._lock = threading.RLock()
        self._revoked: dict[str, float | None] = {}

    def revoke(self, jti: str, expires_at: Any = None) -> None:
        if not isinstance(jti, str) or not jti.strip():
            raise ValueError("jti must be a non-empty string")
        with self._lock:
            self._purge_locked()
            self._revoked[jti] = _utc_timestamp(expires_at)

    def is_revoked(self, jti: str) -> bool:
        with self._lock:
            self._purge_locked()
            return jti in self._revoked

    def _purge_locked(self) -> None:
        now = self._clock()
        expired = [
            key
            for key, expiry in self._revoked.items()
            if expiry is not None and expiry <= now
        ]
        for key in expired:
            self._revoked.pop(key, None)


class RateLimitExceeded(Exception):
    """Raised when a limiter denies a request."""

    def __init__(self, retry_after: int) -> None:
        self.retry_after = max(1, retry_after)
        super().__init__("rate limit exceeded")


class SlidingWindowRateLimiter:
    """Bounded, thread-safe sliding-window limiter.

    Keys are caller-provided identifiers. The limiter never trusts an
    ``X-Forwarded-For`` header unless the embedding application derives a
    trusted key itself.
    """

    def __init__(
        self, limit: int, window_seconds: int, clock: Callable[[], float] = time.time
    ) -> None:
        if limit <= 0 or window_seconds <= 0:
            raise ValueError("limit and window_seconds must be positive")
        self.limit = limit
        self.window_seconds = window_seconds
        self._clock = clock
        self._lock = threading.RLock()
        self._events: MutableMapping[str, deque[float]] = defaultdict(deque)

    def check(self, key: str) -> None:
        now = self._clock()
        cutoff = now - self.window_seconds
        with self._lock:
            events = self._events[key]
            while events and events[0] <= cutoff:
                events.popleft()
            if len(events) >= self.limit:
                raise RateLimitExceeded(int(events[0] + self.window_seconds - now) + 1)
            events.append(now)

    def allow(self, key: str) -> bool:
        try:
            self.check(key)
        except RateLimitExceeded:
            return False
        return True

    def reset(self) -> None:
        with self._lock:
            self._events.clear()


@dataclass(frozen=True)
class AccessDeniedEvent:
    """Safe audit event; secrets and raw bearer tokens are never retained."""

    reason: str
    path: str
    method: str
    client: str
    trace_id: str | None = None
    subject: str | None = None
    jti: str | None = None
    timestamp: float = field(default_factory=time.time)


class AccessDeniedRecorder:
    """In-memory event sink suitable for tests and development logging."""

    def __init__(self, max_events: int = 1000) -> None:
        if max_events <= 0:
            raise ValueError("max_events must be positive")
        self._events: deque[AccessDeniedEvent] = deque(maxlen=max_events)
        self._lock = threading.Lock()

    def record(self, event: AccessDeniedEvent) -> None:
        with self._lock:
            self._events.append(event)
        logger.warning(
            "access denied reason=%s path=%s method=%s client=%s",
            event.reason,
            event.path,
            event.method,
            event.client,
        )

    def snapshot(self) -> tuple[AccessDeniedEvent, ...]:
        with self._lock:
            return tuple(self._events)


def redact_secrets(value: Any, secret_names: Iterable[str] = ()) -> Any:
    """Recursively redact common secret fields without mutating input."""
    names = {name.lower() for name in secret_names}
    names.update(
        {
            "authorization",
            "access_token",
            "refresh_token",
            "password",
            "secret",
            "api_key",
            "token",
        }
    )
    if isinstance(value, Mapping):

        def is_secret_name(key: Any) -> bool:
            normalized = str(key).lower()
            return normalized in names or any(
                marker in normalized
                for marker in (
                    "password",
                    "secret",
                    "token",
                    "authorization",
                    "api_key",
                )
            )

        return {
            key: "[REDACTED]" if is_secret_name(key) else redact_secrets(item, names)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [redact_secrets(item, names) for item in value]
    if isinstance(value, tuple):
        return tuple(redact_secrets(item, names) for item in value)
    return value


def safe_client_id(request: Request) -> str:
    """Return a stable non-secret client identifier based on the peer address."""
    host = request.client.host if request.client else "unknown"
    return hashlib.sha256(host.encode("utf-8")).hexdigest()[:16]


class TokenValidator:
    """PyJWT validator with optional issuer, audience, JTI and revocation checks."""

    def __init__(
        self,
        settings: SecurityHardeningSettings,
        revocations: InMemoryTokenRevocationStore | None = None,
    ) -> None:
        if not settings.secret_key:
            raise ValueError("secret_key must be configured")
        if settings.clock_skew_seconds < 0:
            raise ValueError("clock_skew_seconds must not be negative")
        self.settings = settings
        self.revocations = revocations or InMemoryTokenRevocationStore()

    def decode(self, token: str) -> dict[str, Any]:
        if not isinstance(token, str) or not token:
            raise InvalidTokenError("missing token")
        options = {"require": ["exp", "sub"]}
        if self.settings.require_jti:
            options["require"].append("jti")
        kwargs: dict[str, Any] = {
            "algorithms": [self.settings.algorithm],
            "options": options,
            "leeway": self.settings.clock_skew_seconds,
        }
        if self.settings.issuer is not None:
            kwargs["issuer"] = self.settings.issuer
        if self.settings.audience is not None:
            kwargs["audience"] = self.settings.audience
        claims = jwt.decode(token, self.settings.secret_key, **kwargs)
        jti = claims.get("jti")
        if jti is not None and (not isinstance(jti, str) or not jti.strip()):
            raise InvalidTokenError("invalid jti")
        if jti and self.revocations.is_revoked(jti):
            raise InvalidTokenError("revoked token")
        return claims

    def revoke(self, token: str) -> None:
        claims = jwt.decode(
            token,
            self.settings.secret_key,
            algorithms=[self.settings.algorithm],
            options={"verify_exp": False},
        )
        jti = claims.get("jti")
        if not isinstance(jti, str) or not jti:
            raise ValueError("token has no revocable jti")
        self.revocations.revoke(jti, claims.get("exp"))

    def dependency(self, scopes: Iterable[str] = ()) -> Callable[..., dict[str, Any]]:
        """Return a FastAPI dependency for bearer validation and scope checks."""
        required_scopes = tuple(scopes)
        bearer = HTTPBearer(auto_error=False)

        async def dependency(
            request: Request,
            credentials: HTTPAuthorizationCredentials | None = Security(bearer),
        ) -> dict[str, Any]:
            try:
                if credentials is None or credentials.scheme.lower() != "bearer":
                    raise InvalidTokenError("missing bearer credentials")
                claims = self.decode(credentials.credentials)
                token_scopes = set(str(claims.get("scope", "")).split())
                if any(scope not in token_scopes for scope in required_scopes):
                    raise PermissionError("insufficient_scope")
                return claims
            except PermissionError as error:
                self._deny(request, str(error), claims)
                raise HTTPException(
                    status_code=403, detail="Permiso insuficiente"
                ) from error
            except (InvalidTokenError, jwt.PyJWTError) as error:
                self._deny(request, "invalid_token", None)
                raise HTTPException(
                    status_code=401,
                    detail="Credenciales inválidas",
                    headers={"WWW-Authenticate": "Bearer"},
                ) from error

        return dependency

    def _deny(
        self, request: Request, reason: str, claims: Mapping[str, Any] | None
    ) -> None:
        recorder = getattr(request.app.state, "access_denied_recorder", None)
        if recorder is not None:
            recorder.record(
                AccessDeniedEvent(
                    reason=reason,
                    path=request.url.path,
                    method=request.method,
                    client=safe_client_id(request),
                    trace_id=request.headers.get("X-Trace-Id"),
                    subject=claims.get("sub") if claims else None,
                    jti=claims.get("jti") if claims else None,
                )
            )


class SecurityHardeningMiddleware(BaseHTTPMiddleware):
    """Opt-in login/API limiter middleware with safe 429 responses."""

    def __init__(
        self,
        app: Any,
        settings: SecurityHardeningSettings,
        recorder: AccessDeniedRecorder | None = None,
        login_limiter: SlidingWindowRateLimiter | None = None,
        api_limiter: SlidingWindowRateLimiter | None = None,
    ) -> None:
        super().__init__(app)
        self.settings = settings
        self.recorder = recorder or AccessDeniedRecorder()
        self.login_limiter = login_limiter or SlidingWindowRateLimiter(
            settings.login_rate_limit, settings.login_rate_window_seconds
        )
        self.api_limiter = api_limiter or SlidingWindowRateLimiter(
            settings.api_rate_limit, settings.api_rate_window_seconds
        )

    async def dispatch(self, request: Request, call_next: Callable[..., Any]) -> Any:
        request.app.state.access_denied_recorder = self.recorder
        path = request.url.path
        limiter = (
            self.login_limiter
            if path == self.settings.login_path
            else self.api_limiter
            if any(path.startswith(prefix) for prefix in self.settings.api_prefixes)
            else None
        )
        if limiter is None or path in self.settings.excluded_paths:
            return await call_next(request)
        key = f"{safe_client_id(request)}:{path == self.settings.login_path}"
        try:
            limiter.check(key)
        except RateLimitExceeded as error:
            self.recorder.record(
                AccessDeniedEvent(
                    reason="rate_limited",
                    path=path,
                    method=request.method,
                    client=safe_client_id(request),
                    trace_id=request.headers.get("X-Trace-Id"),
                )
            )
            return JSONResponse(
                {"detail": "Demasiadas solicitudes"},
                status_code=429,
                headers={"Retry-After": str(error.retry_after)},
            )
        return await call_next(request)


def constant_time_secret_equal(left: str, right: str) -> bool:
    """Compare secret values without exposing timing based on a mismatch."""
    return hmac.compare_digest(left.encode("utf-8"), right.encode("utf-8"))
