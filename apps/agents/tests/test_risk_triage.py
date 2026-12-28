from __future__ import annotations

from datetime import UTC, datetime

import httpx
from deeppharma_core import (
    Alert,
    ApiClient,
    ApiClientConfig,
    Prediction,
    RequestContext,
)

from app.risk_triage import (
    MUTATING_OPERATIONS,
    READ_ONLY_OPERATIONS,
    RiskTriageState,
    _prioritize_node,
    _summarize_node,
    invoke_risk_triage,
)


def _prediction() -> dict[str, object]:
    return {
        "id": 10,
        "inventario_id": 20,
        "probabilidad": 0.91,
        "nivel": "CRITICA",
        "horizonte_dias": 30,
        "modelo_version": "baseline-rules-1",
        "generado_en": datetime.now(UTC).isoformat(),
        "dias_cobertura": 2.0,
        "limitaciones": [],
        "origen": "determinista",
        "traceId": "trace-1",
        "adapterOutcome": "SIMULADO_REGISTRADO",
    }


def _alert() -> dict[str, object]:
    return {
        "id": 30,
        "inventario_id": 20,
        "prediccion_id": 10,
        "nivel": "CRITICA",
        "estado": "NUEVA",
        "creada_en": datetime.now(UTC).isoformat(),
    }


def _state() -> RiskTriageState:
    return {
        "context": RequestContext("trace-1", "correlation-1"),
        "limit": 100,
        "predictions": [],
        "alerts": [],
        "prioritized_alerts": [],
        "summary": "",
        "limitations": [],
        "errors": [],
    }


def test_graph_declares_only_read_operations() -> None:
    assert READ_ONLY_OPERATIONS == {
        "GET /api/v1/predictions",
        "GET /api/v1/alerts",
    }
    assert MUTATING_OPERATIONS == set()


def test_prioritize_node_orders_critical_alerts_and_explains_prediction() -> None:
    state = _state()
    state["predictions"] = [Prediction.model_validate(_prediction())]
    state["alerts"] = [Alert.model_validate(_alert())]

    result = _prioritize_node(state)

    assert result["prioritized_alerts"][0].priority == 4
    assert "0.91" in result["prioritized_alerts"][0].rationale


def test_summarize_node_marks_human_review_and_partial_data() -> None:
    state = _state()
    state["errors"] = ["Alerts unavailable: timeout"]

    result = _summarize_node(state)

    assert "incomplete source data" in result["summary"]
    assert "Human review" in result["summary"]


def test_full_graph_uses_only_typed_read_client_calls() -> None:
    calls: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(f"{request.method} {request.url.path}")
        if request.url.path.endswith("/predictions"):
            return httpx.Response(200, json=[_prediction()])
        if request.url.path.endswith("/alerts"):
            return httpx.Response(200, json=[_alert()])
        raise AssertionError(f"unexpected endpoint: {request.url.path}")

    client = ApiClient(
        ApiClientConfig(base_url="https://api.example.test", max_retries=0),
        transport=httpx.MockTransport(handler),
    )
    try:
        result = invoke_risk_triage(
            client,
            context=RequestContext("trace-graph", "correlation-graph"),
            limit=25,
        )
    finally:
        client.close()

    assert calls == ["GET /api/v1/predictions", "GET /api/v1/alerts"]
    assert result.total_alerts == 1
    assert result.prioritized_alerts[0].alert_id == 30
    assert result.read_only is True
    assert result.human_review_required is True
