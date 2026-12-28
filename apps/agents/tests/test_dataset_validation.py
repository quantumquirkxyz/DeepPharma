from __future__ import annotations

import httpx
import pytest
from deeppharma_core import ApiClient, ApiClientConfig, RequestContext

from app.dataset_validation import (
    MUTATING_OPERATIONS,
    READ_ONLY_OPERATIONS,
    DatasetValidationRequest,
    invoke_dataset_validation,
)


def test_dataset_validation_declares_one_explicit_write() -> None:
    assert MUTATING_OPERATIONS == {"POST /api/v1/datasets/validate"}
    assert READ_ONLY_OPERATIONS == set()


def test_first_invocation_proposes_without_calling_persisting_endpoint() -> None:
    calls: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        return httpx.Response(
            200,
            json={},
        )

    client = ApiClient(
        ApiClientConfig(base_url="https://api.example.test", max_retries=0),
        transport=httpx.MockTransport(handler),
    )
    try:
        response = invoke_dataset_validation(
            client,
            context=RequestContext("trace-graph", "correlation-graph"),
            payload=DatasetValidationRequest(
                version="v1",
                fuente="fixture",
                registros=[
                    {"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": -1}
                ],
                idempotency_key="dataset-graph-1",
            ),
        )
    finally:
        client.close()

    assert calls == []
    assert response.action_status == "PROPOSED"
    assert response.estado == "PENDIENTE_APROBACION"
    assert "not persisted" in response.summary
    assert response.inventory_mutated is False
    assert response.human_review_required is True


def test_valid_approval_is_the_only_path_to_persist_and_explains_errors() -> None:
    calls: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        assert request.method == "POST"
        assert request.url.path == "/api/v1/datasets/validate"
        assert request.headers["Idempotency-Key"] == "dataset-graph-1"
        assert request.headers["X-Trace-Id"] == "trace-graph"
        return httpx.Response(
            200,
            json={
                "dataset_id": 9,
                "estado": "RECHAZADO",
                "registros": 1,
                "errores": [
                    {
                        "fila": 1,
                        "codigo": "NEGATIVE_STOCK",
                        "mensaje": "El stock no puede ser negativo",
                    }
                ],
                "limitaciones": [],
                "traceId": "trace-graph",
            },
        )

    client = ApiClient(
        ApiClientConfig(base_url="https://api.example.test", max_retries=0),
        transport=httpx.MockTransport(handler),
    )
    try:
        response = invoke_dataset_validation(
            client,
            context=RequestContext("trace-graph", "correlation-graph"),
            payload=DatasetValidationRequest(
                version="v1",
                fuente="fixture",
                registros=[
                    {"medicamento_id": 1, "centro_salud_id": 1, "stock_actual": -1}
                ],
                idempotency_key="dataset-graph-1",
                approval_token="APPROVE_DATASET_VALIDATION",
            ),
        )
    finally:
        client.close()

    assert len(calls) == 1
    assert response.action_status == "PERSISTED"
    assert response.row_error_explanations[0].fila == 1
    assert "zero or a positive" in response.row_error_explanations[0].explicacion
    assert response.inventory_mutated is False
    assert response.human_review_required is True


def test_invalid_approval_does_not_call_persisting_endpoint() -> None:
    calls: list[httpx.Request] = []
    client = ApiClient(
        ApiClientConfig(base_url="https://api.example.test", max_retries=0),
        transport=httpx.MockTransport(lambda request: calls.append(request)),
    )
    try:
        response = invoke_dataset_validation(
            client,
            context=RequestContext("trace-graph", "correlation-graph"),
            payload=DatasetValidationRequest(
                version="v1",
                fuente="fixture",
                registros=[],
                idempotency_key="dataset-graph-1",
                approval_token="not-an-approval",
            ),
        )
    finally:
        client.close()

    assert calls == []
    assert response.action_status == "PROPOSED"
    assert "Invalid approval token" in response.summary


def test_dataset_validation_requires_idempotency_key() -> None:
    with pytest.raises(ValueError):
        DatasetValidationRequest(
            version="v1",
            fuente="fixture",
            registros=[],
            idempotency_key="",
        )
