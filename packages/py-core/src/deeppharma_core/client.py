from __future__ import annotations

import random
import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Self, TypeVar
from uuid import uuid4

import httpx
from opentelemetry import trace
from opentelemetry.trace import Status, StatusCode

from .models import (
    Alert,
    DatasetValidationResult,
    JsonObject,
    Prediction,
    TokenResponse,
)

T = TypeVar("T")
Sleep = Callable[[float], None]
tracer = trace.get_tracer("deeppharma.py-core")


@dataclass(frozen=True)
class RequestContext:
    trace_id: str
    correlation_id: str

    @classmethod
    def create(cls) -> RequestContext:
        return cls(trace_id=str(uuid4()), correlation_id=str(uuid4()))


@dataclass(frozen=True)
class ApiClientConfig:
    base_url: str
    access_token: str | None = None
    timeout: float = 10.0
    max_retries: int = 2
    backoff_base: float = 0.25


class ApiError(RuntimeError):
    def __init__(
        self,
        status_code: int,
        message: str,
        *,
        trace_id: str | None = None,
        response_body: object | None = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.trace_id = trace_id
        self.response_body = response_body


class ApiClient:
    """Typed, bounded transport for the versioned DeepPharma HTTP APIs."""

    _retryable_statuses = frozenset({408, 425, 429, 500, 502, 503, 504})

    def __init__(
        self,
        config: ApiClientConfig,
        *,
        transport: httpx.BaseTransport | None = None,
        sleep: Sleep = time.sleep,
        random_value: Callable[[], float] = random.random,
    ) -> None:
        self._config = config
        self._access_token = config.access_token
        self._sleep = sleep
        self._random = random_value
        self._client = httpx.Client(
            base_url=config.base_url.rstrip("/"),
            timeout=config.timeout,
            transport=transport,
        )

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *args: object) -> None:
        self.close()

    def close(self) -> None:
        self._client.close()

    def login(self, username: str, password: str) -> TokenResponse:
        response = self._request(
            "POST",
            "/api/v1/token",
            data={"username": username, "password": password},
            retry_allowed=False,
        )
        token = TokenResponse.model_validate(response.json())
        self._access_token = token.access_token
        return token

    def get_predictions(
        self, *, limit: int = 100, context: RequestContext | None = None
    ) -> list[Prediction]:
        response = self._request(
            "GET",
            "/api/v1/predictions",
            params={"limit": limit},
            context=context,
        )
        return [Prediction.model_validate(item) for item in response.json()]

    def get_alerts(
        self, *, limit: int = 100, context: RequestContext | None = None
    ) -> list[Alert]:
        response = self._request(
            "GET",
            "/api/v1/alerts",
            params={"limit": limit},
            context=context,
        )
        return [Alert.model_validate(item) for item in response.json()]

    def validate_dataset(
        self,
        *,
        version: str,
        fuente: str,
        registros: list[JsonObject],
        context: RequestContext | None = None,
        idempotency_key: str | None = None,
    ) -> DatasetValidationResult:
        response = self._request(
            "POST",
            "/api/v1/datasets/validate",
            json={"version": version, "fuente": fuente, "registros": registros},
            context=context,
            idempotency_key=idempotency_key,
        )
        return DatasetValidationResult.model_validate(response.json())

    def agents_health(self, *, context: RequestContext | None = None) -> JsonObject:
        return self._request("GET", "/api/v1/agents/health", context=context).json()

    def api_health(self, *, context: RequestContext | None = None) -> JsonObject:
        return self._request("GET", "/api/v1/health", context=context).json()

    def _request(
        self,
        method: str,
        path: str,
        *,
        context: RequestContext | None = None,
        idempotency_key: str | None = None,
        retry_allowed: bool = True,
        **kwargs: Any,
    ) -> httpx.Response:
        request_context = context or RequestContext.create()
        headers = dict(kwargs.pop("headers", {}) or {})
        headers.setdefault("X-Trace-Id", request_context.trace_id)
        headers.setdefault("X-Correlation-Id", request_context.correlation_id)
        if self._access_token:
            headers.setdefault("Authorization", f"Bearer {self._access_token}")
        if idempotency_key:
            headers["Idempotency-Key"] = idempotency_key

        can_retry = retry_allowed and (
            method.upper() in {"GET", "HEAD", "OPTIONS"} or idempotency_key is not None
        )
        attempts = self._config.max_retries if can_retry else 0
        for attempt in range(attempts + 1):
            with tracer.start_as_current_span("deeppharma.api.request") as span:
                span.set_attributes(
                    {
                        "service.name": "deeppharma-py-core",
                        "deeppharma.trace_id": request_context.trace_id,
                        "deeppharma.correlation_id": request_context.correlation_id,
                        "http.method": method,
                        "http.route": path,
                    }
                )
                try:
                    response = self._client.request(
                        method, path, headers=headers, **kwargs
                    )
                except httpx.RequestError as error:
                    span.set_status(Status(StatusCode.ERROR))
                    if attempt >= attempts:
                        raise ApiError(
                            503, str(error), trace_id=request_context.trace_id
                        ) from error
                    self._backoff(attempt)
                    continue
                span.set_attribute("http.status_code", response.status_code)
                if (
                    response.status_code in self._retryable_statuses
                    and attempt < attempts
                ):
                    self._backoff(attempt)
                    continue
                if response.is_error:
                    span.set_status(Status(StatusCode.ERROR))
                    self._raise_api_error(response, request_context)
                return response
        raise AssertionError("request loop must return or raise")

    def _backoff(self, attempt: int) -> None:
        delay = self._config.backoff_base * (2**attempt) * (1 + self._random())
        self._sleep(delay)

    @staticmethod
    def _raise_api_error(response: httpx.Response, context: RequestContext) -> None:
        try:
            body: object = response.json()
        except ValueError:
            body = response.text
        trace_id = response.headers.get("X-Trace-Id") or context.trace_id
        message = f"DeepPharma API request failed with HTTP {response.status_code}"
        if isinstance(body, dict) and isinstance(body.get("message"), str):
            message = body["message"]
        raise ApiError(
            response.status_code,
            message,
            trace_id=trace_id,
            response_body=body,
        )
