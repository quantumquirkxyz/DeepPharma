from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime

import httpx
import pytest

from deeppharma_core import ApiClient, ApiClientConfig, ApiError, RequestContext


def _client(
    handler: Callable[[httpx.Request], httpx.Response],
    *,
    access_token: str | None = "token-123",
    sleeps: list[float] | None = None,
    max_retries: int = 2,
) -> ApiClient:
    return ApiClient(
        ApiClientConfig(
            base_url="https://api.example.test",
            access_token=access_token,
            max_retries=max_retries,
            backoff_base=0.01,
        ),
        transport=httpx.MockTransport(handler),
        sleep=(sleeps if sleeps is not None else []).append,
        random_value=lambda: 0.0,
    )


def test_predictions_are_typed_and_propagate_auth_and_trace_headers() -> None:
    context = RequestContext("trace-1", "correlation-1")

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Bearer token-123"
        assert request.headers["X-Trace-Id"] == "trace-1"
        assert request.headers["X-Correlation-Id"] == "correlation-1"
        assert request.url.params["limit"] == "10"
        return httpx.Response(
            200,
            json=[
                {
                    "id": 4,
                    "inventario_id": 8,
                    "probabilidad": 0.91,
                    "nivel": "CRITICA",
                    "horizonte_dias": 30,
                    "modelo_version": "baseline-rules-1",
                    "generado_en": datetime.now(UTC).isoformat(),
                    "dias_cobertura": 2.5,
                    "limitaciones": [],
                    "origen": "determinista",
                    "traceId": "trace-1",
                    "adapterOutcome": "SIMULADO_REGISTRADO",
                }
            ],
        )

    client = _client(handler)
    try:
        predictions = client.get_predictions(limit=10, context=context)
    finally:
        client.close()

    assert predictions[0].id == 4
    assert predictions[0].nivel.value == "CRITICA"
    assert predictions[0].trace_id == "trace-1"


def test_login_validates_token_and_uses_it_for_later_requests() -> None:
    seen_authorization: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/v1/token":
            assert request.content == b"username=alice&password=secret"
            return httpx.Response(
                200, json={"access_token": "new-token", "token_type": "bearer"}
            )
        seen_authorization.append(request.headers["Authorization"])
        return httpx.Response(200, json=[])

    client = _client(handler, access_token=None, max_retries=0)
    try:
        token = client.login("alice", "secret")
        client.get_alerts()
    finally:
        client.close()

    assert token.access_token == "new-token"
    assert seen_authorization == ["Bearer new-token"]


def test_auth_failure_surfaces_typed_api_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            401,
            headers={"X-Trace-Id": "server-trace"},
            json={"code": "AUTHENTICATION_REQUIRED", "message": "Token inválido"},
        )

    client = _client(handler, max_retries=0)
    try:
        with pytest.raises(ApiError) as raised:
            client.get_alerts()
    finally:
        client.close()

    assert raised.value.status_code == 401
    assert raised.value.trace_id == "server-trace"
    assert str(raised.value) == "Token inválido"


def test_transient_read_error_retries_with_exponential_backoff() -> None:
    responses = iter([httpx.Response(503), httpx.Response(200, json=[])])
    sleeps: list[float] = []

    def handler(request: httpx.Request) -> httpx.Response:
        return next(responses)

    client = _client(handler, sleeps=sleeps)
    try:
        assert client.get_alerts() == []
    finally:
        client.close()

    assert sleeps == [0.01]


def test_write_does_not_retry_without_idempotency_key() -> None:
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(503)

    client = _client(handler)
    try:
        with pytest.raises(ApiError) as raised:
            client.validate_dataset(
                version="v1",
                fuente="fixture",
                registros=[],
            )
    finally:
        client.close()

    assert raised.value.status_code == 503
    assert calls == 1


def test_dataset_write_can_retry_only_with_idempotency_key() -> None:
    responses = iter(
        [
            httpx.Response(503),
            httpx.Response(
                200,
                json={
                    "dataset_id": 7,
                    "estado": "VALIDO",
                    "registros": 0,
                    "errores": [],
                    "limitaciones": [],
                    "traceId": "trace-2",
                },
            ),
        ]
    )
    seen_keys: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen_keys.append(request.headers["Idempotency-Key"])
        return next(responses)

    client = _client(handler)
    try:
        result = client.validate_dataset(
            version="v1",
            fuente="fixture",
            registros=[],
            idempotency_key="dataset-123",
        )
    finally:
        client.close()

    assert result.dataset_id == 7
    assert seen_keys == ["dataset-123", "dataset-123"]
