from __future__ import annotations

import os
import sys

import httpx
from deeppharma_core import ApiClient, ApiClientConfig, RequestContext
from fastapi.testclient import TestClient
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

os.environ.setdefault("SECRET_KEY", "test-only-key-with-at-least-32-bytes")

from app.main import app as api_app
from app.auth import create_access_token
from test_health import seed_reference_data

_GRAPH_PATH = Path(__file__).parents[2] / "agents" / "app" / "dataset_validation.py"
_GRAPH_SPEC = spec_from_file_location("dataset_validation_graph", _GRAPH_PATH)
assert _GRAPH_SPEC is not None and _GRAPH_SPEC.loader is not None
_GRAPH_MODULE = module_from_spec(_GRAPH_SPEC)
sys.modules["dataset_validation_graph"] = _GRAPH_MODULE
_GRAPH_SPEC.loader.exec_module(_GRAPH_MODULE)
DatasetValidationRequest = _GRAPH_MODULE.DatasetValidationRequest
invoke_dataset_validation = _GRAPH_MODULE.invoke_dataset_validation


def test_graph_calls_real_api_and_preserves_correlation_headers() -> None:
    seed_reference_data()
    api_client = TestClient(api_app)
    token = create_access_token(
        "test.user", ["inventory:read", "inventory:write", "alerts:manage"]
    )
    calls: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request.url.path)
        response = api_client.request(
            request.method,
            request.url.path,
            headers=dict(request.headers),
            content=request.content,
        )
        return httpx.Response(
            response.status_code,
            headers=dict(response.headers),
            content=response.content,
            request=request,
        )

    transport_client = ApiClient(
        ApiClientConfig(
            base_url="http://testserver",
            access_token=token,
            max_retries=0,
        ),
        transport=httpx.MockTransport(handler),
    )
    try:
        proposal = invoke_dataset_validation(
            transport_client,
            context=RequestContext("integration-trace", "integration-correlation"),
            payload=DatasetValidationRequest(
                version="integration-v1",
                fuente="integration",
                registros=[
                    {
                        "medicamento_id": 1,
                        "centro_salud_id": 1,
                        "stock_actual": -3,
                    }
                ],
                idempotency_key="integration-dataset-validation-1",
            ),
        )
        assert proposal.action_status == "PROPOSED"
        assert proposal.estado == "PENDIENTE_APROBACION"
        assert proposal.proposal_id is not None
        assert calls == []

        result = invoke_dataset_validation(
            transport_client,
            context=RequestContext("integration-trace", "integration-correlation"),
            payload=DatasetValidationRequest(
                version="integration-v1",
                fuente="integration",
                registros=[
                    {
                        "medicamento_id": 1,
                        "centro_salud_id": 1,
                        "stock_actual": -3,
                    }
                ],
                idempotency_key="integration-dataset-validation-1",
                proposal_id=proposal.proposal_id,
                approval=True,
            ),
        )
    finally:
        transport_client.close()
        api_client.close()

    assert result.estado == "RECHAZADO"
    assert result.trace_id == "integration-trace"
    assert result.correlation_id == "integration-correlation"
    assert result.row_error_explanations[0].codigo == "NEGATIVE_STOCK"
    assert calls == ["/api/v1/datasets/validate"]
