from __future__ import annotations

import importlib.util
import os
import sys
import types
from pathlib import Path

import httpx
from fastapi.testclient import TestClient

os.environ.setdefault("SECRET_KEY", "test-only-key-with-at-least-32-bytes")
sys.path.insert(0, str(Path(__file__).parents[3] / "packages" / "py-core" / "src"))

from app.main import app as api_app


def _load_agents_app():
    agents_root = Path(__file__).parents[2] / "agents" / "app"
    package = types.ModuleType("agents_service")
    package.__path__ = [str(agents_root)]  # type: ignore[attr-defined]
    sys.modules["agents_service"] = package

    for module_name in ("observability", "main"):
        qualified_name = f"agents_service.{module_name}"
        spec = importlib.util.spec_from_file_location(
            qualified_name, agents_root / f"{module_name}.py"
        )
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        sys.modules[qualified_name] = module
        spec.loader.exec_module(module)
    return sys.modules["agents_service.main"].app, sys.modules[
        "agents_service.observability"
    ]


def test_agent_call_and_api_request_share_one_trace_id(caplog) -> None:
    agents_app, observability = _load_agents_app()
    api_test_client = TestClient(api_app)

    class ApiForwardingTransport(httpx.BaseTransport):
        def handle_request(self, request: httpx.Request) -> httpx.Response:
            response = api_test_client.request(
                request.method,
                request.url.raw_path.decode("ascii"),
                headers=dict(request.headers),
                content=request.content,
            )
            return httpx.Response(
                response.status_code,
                headers=dict(response.headers),
                content=response.content,
                request=request,
            )

    @agents_app.get("/internal/test-api-health")
    def call_api_health() -> dict[str, str]:
        from deeppharma_core import ApiClient, ApiClientConfig, RequestContext

        with ApiClient(
            ApiClientConfig(base_url="http://api.test", max_retries=0),
            transport=ApiForwardingTransport(),
        ) as client:
            return client.api_health(
                context=RequestContext(
                    observability.trace_id_context.get() or "",
                    observability.correlation_id_context.get() or "",
                )
            )

    observability.span_processor.spans.clear()
    trace_id = "12345678-1234-5678-1234-567812345678"
    correlation_id = "correlation-agent-api-1"

    with caplog.at_level("INFO"):
        response = TestClient(agents_app).get(
            "/internal/test-api-health",
            headers={
                "X-Trace-Id": trace_id,
                "X-Correlation-Id": correlation_id,
            },
        )

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "deeppharma-api"}
    assert response.headers["X-Trace-Id"] == trace_id
    assert response.headers["X-Correlation-Id"] == correlation_id

    api_records = [
        record
        for record in caplog.records
        if record.name == "deeppharma.api" and record.event == "request.completed"
    ]
    assert api_records
    assert api_records[-1].trace_id == trace_id
    assert api_records[-1].correlation_id == correlation_id

    spans = {
        span.name: span
        for span in observability.span_processor.spans
        if span.name in {"agents.request", "deeppharma.api.request"}
    }
    assert set(spans) == {"agents.request", "deeppharma.api.request"}
    assert spans["agents.request"].attributes["deeppharma.trace_id"] == trace_id
    assert spans["deeppharma.api.request"].attributes["deeppharma.trace_id"] == trace_id
    assert spans["agents.request"].trace_id == spans["deeppharma.api.request"].trace_id
    assert (
        spans["agents.request"].attributes["deeppharma.correlation_id"]
        == correlation_id
    )
