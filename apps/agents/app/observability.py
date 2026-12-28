from __future__ import annotations

import json
import logging
from contextvars import ContextVar
from dataclasses import dataclass
from typing import Any
from uuid import uuid4

from fastapi import Request
from opentelemetry import trace
from opentelemetry.context import Context
from opentelemetry.sdk.trace import ReadableSpan, Span, SpanProcessor, TracerProvider
from opentelemetry.trace import SpanKind, Status, StatusCode
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

logger = logging.getLogger("deeppharma.agents")

trace_id_context: ContextVar[str | None] = ContextVar("trace_id", default=None)
correlation_id_context: ContextVar[str | None] = ContextVar(
    "correlation_id", default=None
)


@dataclass
class RecordedSpan:
    name: str
    trace_id: str
    attributes: dict[str, Any]


class RecordingSpanProcessor(SpanProcessor):
    """Small in-process span sink for deterministic service evidence/tests."""

    def __init__(self) -> None:
        self.spans: list[RecordedSpan] = []

    def on_start(self, span: Span, parent_context: Context | None = None) -> None:
        return None

    def on_end(self, span: ReadableSpan) -> None:
        self.spans.append(
            RecordedSpan(
                name=span.name,
                trace_id=f"{span.context.trace_id:032x}",
                attributes=dict(span.attributes),
            )
        )

    def shutdown(self) -> None:
        return None

    def force_flush(self, timeout_millis: int = 30000) -> bool:
        return True


span_processor = RecordingSpanProcessor()
configured_provider = trace.get_tracer_provider()
if isinstance(configured_provider, TracerProvider):
    tracer_provider = configured_provider
else:
    tracer_provider = TracerProvider()
    trace.set_tracer_provider(tracer_provider)
tracer_provider.add_span_processor(span_processor)
tracer = tracer_provider.get_tracer("deeppharma.agents")


def _log_context() -> dict[str, str | None]:
    return {
        "trace_id": trace_id_context.get(),
        "correlation_id": correlation_id_context.get(),
        "service": "agents",
    }


class TraceContextMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        trace_id = request.headers.get("X-Trace-Id") or str(uuid4())
        correlation_id = request.headers.get("X-Correlation-Id") or str(uuid4())
        trace_token = trace_id_context.set(trace_id)
        correlation_token = correlation_id_context.set(correlation_id)
        request.state.trace_id = trace_id
        request.state.correlation_id = correlation_id
        try:
            with tracer.start_as_current_span(
                "agents.request",
                kind=SpanKind.SERVER,
            ) as span:
                span.set_attributes(
                    {
                        "service.name": "deeppharma-agents",
                        "deeppharma.trace_id": trace_id,
                        "deeppharma.correlation_id": correlation_id,
                        "http.method": request.method,
                        "http.route": request.url.path,
                    }
                )
                logger.info(
                    "agents.request.started",
                    extra={**_log_context(), "event": "request.started"},
                )
                response = await call_next(request)
                span.set_attribute("http.status_code", response.status_code)
                if response.status_code >= 500:
                    span.set_status(Status(StatusCode.ERROR))
                logger.info(
                    "agents.request.completed",
                    extra={
                        **_log_context(),
                        "event": "request.completed",
                        "status_code": response.status_code,
                    },
                )
                response.headers["X-Trace-Id"] = trace_id
                response.headers["X-Correlation-Id"] = correlation_id
                return response
        finally:
            trace_id_context.reset(trace_token)
            correlation_id_context.reset(correlation_token)


class StructuredLogFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "message": record.getMessage(),
            "service": getattr(record, "service", "agents"),
            "traceId": getattr(record, "trace_id", None),
            "correlationId": getattr(record, "correlation_id", None),
            "event": getattr(record, "event", None),
        }
        return json.dumps(payload, sort_keys=True)


def configure_logging() -> None:
    if logger.handlers:
        return
    handler = logging.StreamHandler()
    handler.setFormatter(StructuredLogFormatter())
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
