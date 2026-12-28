from __future__ import annotations

import importlib.util
import os
import sys
import types
from pathlib import Path

import httpx
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

os.environ.setdefault("SECRET_KEY", "test-only-key-with-at-least-32-bytes")
sys.path.insert(0, str(Path(__file__).parents[3] / "packages" / "py-core" / "src"))

from deeppharma_core import ApiClient, ApiClientConfig
from app.auth import create_access_token
from app.database import Base, get_db
from app.main import app as api_app
from app.models import CentroSalud, Usuario


def _load_agents_app():
    agents_root = Path(__file__).parents[2] / "agents" / "app"
    package = types.ModuleType("risk_triage_agents")
    package.__path__ = [str(agents_root)]  # type: ignore[attr-defined]
    sys.modules["risk_triage_agents"] = package

    for module_name in ("observability", "risk_triage", "main"):
        qualified_name = f"risk_triage_agents.{module_name}"
        spec = importlib.util.spec_from_file_location(
            qualified_name, agents_root / f"{module_name}.py"
        )
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        sys.modules[qualified_name] = module
        spec.loader.exec_module(module)
    return (
        sys.modules["risk_triage_agents.main"].app,
        sys.modules["risk_triage_agents.main"].get_api_client,
        sys.modules["risk_triage_agents.observability"],
    )


def test_real_graph_invocation_reads_api_and_preserves_one_trace() -> None:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    testing_session = sessionmaker(bind=engine)
    db = testing_session()
    center = CentroSalud(id=1, nombre="Pilot center")
    user = Usuario(
        username="triage.user", hashed_password="not-used", rol="farmaceutico"
    )
    user.centros.append(center)
    db.add(user)
    db.commit()
    db.close()

    def override_get_db():
        session = testing_session()
        try:
            yield session
        finally:
            session.close()

    previous_db_override = api_app.dependency_overrides.get(get_db)
    api_app.dependency_overrides[get_db] = override_get_db
    api_test_client = TestClient(api_app)
    calls: list[str] = []

    class ApiForwardingTransport(httpx.BaseTransport):
        def handle_request(self, request: httpx.Request) -> httpx.Response:
            calls.append(f"{request.method} {request.url.path}")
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

    agents_app, get_api_client, observability = _load_agents_app()
    access_token = create_access_token("triage.user", ["inventory:read"])
    api_client = ApiClient(
        ApiClientConfig(
            base_url="http://api.test",
            access_token=access_token,
            max_retries=0,
        ),
        transport=ApiForwardingTransport(),
    )
    agents_app.dependency_overrides[get_api_client] = lambda: api_client
    observability.span_processor.spans.clear()
    trace_id = "12345678-1234-5678-1234-567812345678"
    correlation_id = "risk-triage-correlation-1"

    try:
        response = TestClient(agents_app).post(
            "/api/v1/agents/risk-triage",
            json={"limit": 10},
            headers={
                "Authorization": f"Bearer {access_token}",
                "X-Trace-Id": trace_id,
                "X-Correlation-Id": correlation_id,
            },
        )
    finally:
        api_client.close()
        agents_app.dependency_overrides.clear()
        if previous_db_override is None:
            api_app.dependency_overrides.pop(get_db, None)
        else:
            api_app.dependency_overrides[get_db] = previous_db_override

    assert response.status_code == 200
    body = response.json()
    assert body["total_alerts"] == 0
    assert body["read_only"] is True
    assert body["human_review_required"] is True
    assert body["traceId"] == trace_id
    assert body["correlationId"] == correlation_id
    assert calls == ["GET /api/v1/predictions", "GET /api/v1/alerts"]

    graph_spans = [
        span
        for span in observability.span_processor.spans
        if span.name in {"agents.request", "deeppharma.api.request"}
    ]
    assert len(graph_spans) == 3
    assert all(
        span.attributes["deeppharma.trace_id"] == trace_id for span in graph_spans
    )
    assert len({span.trace_id for span in graph_spans}) == 1
