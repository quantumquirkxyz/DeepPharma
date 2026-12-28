from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from uuid import UUID

import httpx
import pytest
from deeppharma_core import ApiClient, ApiClientConfig, RequestContext

from app.dataset_validation import (
    MUTATING_OPERATIONS,
    PROPOSAL_STORE,
    READ_ONLY_OPERATIONS,
    DatasetProposalStore,
    DatasetValidationRequest,
    invoke_dataset_validation,
)


@pytest.fixture(autouse=True)
def clear_proposals() -> None:
    PROPOSAL_STORE.clear()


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
    assert isinstance(response.proposal_id, UUID)
    assert "not persisted" in response.summary
    assert response.inventory_mutated is False
    assert response.human_review_required is True


def test_matching_approval_is_the_only_path_to_persist_and_explains_errors() -> None:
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
        proposal = invoke_dataset_validation(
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
        assert calls == []
        assert proposal.proposal_id is not None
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
                proposal_id=proposal.proposal_id,
                approval=True,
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


def test_guessed_proposal_id_does_not_call_persisting_endpoint() -> None:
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
                proposal_id=UUID("00000000-0000-0000-0000-000000000001"),
                approval=True,
            ),
        )
    finally:
        client.close()

    assert calls == []
    assert response.action_status == "REJECTED"
    assert response.estado == "APROBACION_RECHAZADA"
    assert "unknown, expired" in response.summary


def test_stolen_proposal_id_with_mismatched_payload_and_key_does_not_persist() -> None:
    calls: list[httpx.Request] = []
    client = ApiClient(
        ApiClientConfig(base_url="https://api.example.test", max_retries=0),
        transport=httpx.MockTransport(lambda request: calls.append(request)),
    )
    try:
        proposal = invoke_dataset_validation(
            client,
            context=RequestContext("trace-graph", "correlation-graph"),
            payload=DatasetValidationRequest(
                version="v1",
                fuente="fixture",
                registros=[{"medicamento_id": 1}],
                idempotency_key="dataset-graph-1",
            ),
        )
        assert proposal.proposal_id is not None
        response = invoke_dataset_validation(
            client,
            context=RequestContext("trace-graph", "correlation-graph"),
            payload=DatasetValidationRequest(
                version="v1",
                fuente="fixture",
                registros=[{"medicamento_id": 2}],
                idempotency_key="different-key",
                proposal_id=proposal.proposal_id,
                approval=True,
            ),
        )
    finally:
        client.close()

    assert calls == []
    assert response.action_status == "REJECTED"
    assert "does not match" in response.summary


def test_expired_proposal_cannot_be_claimed() -> None:
    now = [100.0]
    store = DatasetProposalStore(ttl_seconds=300, clock=lambda: now[0])
    proposal_id = store.create(
        version="v1",
        fuente="fixture",
        registros=[],
        idempotency_key="dataset-graph-1",
    )
    now[0] = 400.0

    assert (
        store.claim(
            proposal_id=proposal_id,
            version="v1",
            fuente="fixture",
            registros=[],
            idempotency_key="dataset-graph-1",
        )
        is False
    )


def test_proposal_claim_is_single_use_under_concurrency() -> None:
    store = DatasetProposalStore()
    proposal_id = store.create(
        version="v1",
        fuente="fixture",
        registros=[],
        idempotency_key="dataset-graph-1",
    )

    def claim() -> bool:
        return store.claim(
            proposal_id=proposal_id,
            version="v1",
            fuente="fixture",
            registros=[],
            idempotency_key="dataset-graph-1",
        )

    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(lambda _: claim(), range(2)))

    assert sorted(results) == [False, True]


def test_dataset_validation_requires_idempotency_key() -> None:
    with pytest.raises(ValueError):
        DatasetValidationRequest(
            version="v1",
            fuente="fixture",
            registros=[],
            idempotency_key="",
        )
