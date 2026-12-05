import time

import jwt
import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.security_hardening import (
    AccessDeniedRecorder,
    InMemoryTokenRevocationStore,
    RateLimitExceeded,
    SecurityHardeningMiddleware,
    SecurityHardeningSettings,
    SlidingWindowRateLimiter,
    TokenValidator,
    redact_secrets,
)

KEY = "security-test-key-with-enough-entropy"


def make_token(**claims):
    base = {"sub": "alice", "exp": int(time.time()) + 300, **claims}
    return jwt.encode(base, KEY, algorithm="HS256")


def test_validator_enforces_configured_issuer_audience_and_jti():
    validator = TokenValidator(
        SecurityHardeningSettings(
            secret_key=KEY, issuer="deeppharma", audience="api", require_jti=True
        )
    )
    token = make_token(iss="deeppharma", aud="api", jti="jti-1")
    assert validator.decode(token)["sub"] == "alice"
    with pytest.raises(jwt.InvalidTokenError):
        validator.decode(make_token(iss="other", aud="api", jti="jti-2"))
    with pytest.raises(jwt.InvalidTokenError):
        validator.decode(make_token(iss="deeppharma", aud="api"))


def test_revocation_is_expiring_and_validator_rejects_revoked_jti():
    now = [100.0]
    store = InMemoryTokenRevocationStore(clock=lambda: now[0])
    store.revoke("jti-1", 101)
    assert store.is_revoked("jti-1")
    now[0] = 102
    assert not store.is_revoked("jti-1")

    validator = TokenValidator(SecurityHardeningSettings(secret_key=KEY), store)
    token = make_token(jti="jti-2")
    validator.revoke(token)
    with pytest.raises(jwt.InvalidTokenError):
        validator.decode(token)


def test_rate_limiter_is_bounded_and_reports_retry_after():
    now = [10.0]
    limiter = SlidingWindowRateLimiter(2, 60, clock=lambda: now[0])
    limiter.check("client")
    limiter.check("client")
    with pytest.raises(RateLimitExceeded) as error:
        limiter.check("client")
    assert error.value.retry_after == 61
    now[0] = 71
    assert limiter.allow("client")


def test_redaction_does_not_mutate_input_and_hides_nested_secrets():
    original = {
        "password": "p",
        "nested": {"Authorization": "Bearer secret", "safe": 1},
    }
    assert redact_secrets(original) == {
        "password": "[REDACTED]",
        "nested": {"Authorization": "[REDACTED]", "safe": 1},
    }
    assert original["password"] == "p"


def test_middleware_limits_login_and_records_safe_denial_event():
    app = FastAPI()
    recorder = AccessDeniedRecorder()
    app.add_middleware(
        SecurityHardeningMiddleware,
        settings=SecurityHardeningSettings(
            secret_key=KEY, login_rate_limit=1, login_rate_window_seconds=60
        ),
        recorder=recorder,
    )

    @app.post("/token")
    def token():
        return {"ok": True}

    client = TestClient(app)
    assert client.post("/token").status_code == 200
    response = client.post("/token", headers={"Authorization": "Bearer super-secret"})
    assert response.status_code == 429
    assert response.headers["Retry-After"]
    events = recorder.snapshot()
    assert events[-1].reason == "rate_limited"
    assert "super-secret" not in str(events[-1])


def test_dependency_rejects_missing_token_and_records_event():
    app = FastAPI()
    recorder = AccessDeniedRecorder()
    validator = TokenValidator(SecurityHardeningSettings(secret_key=KEY))
    app.state.access_denied_recorder = recorder

    @app.get("/private")
    async def private(claims=Depends(validator.dependency())):
        return claims

    app.add_middleware(
        SecurityHardeningMiddleware,
        settings=SecurityHardeningSettings(secret_key=KEY),
        recorder=recorder,
    )
    response = TestClient(app).get("/private")
    assert response.status_code == 401
    assert recorder.snapshot()[-1].reason == "invalid_token"
