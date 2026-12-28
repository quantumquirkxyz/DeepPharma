from __future__ import annotations

from typing import TypedDict

from deeppharma_core import Alert, ApiClient, ApiError, Prediction, RequestContext
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, ConfigDict, Field

READ_ONLY_OPERATIONS: frozenset[str] = frozenset(
    {
        "GET /api/v1/predictions",
        "GET /api/v1/alerts",
    }
)
MUTATING_OPERATIONS: frozenset[str] = frozenset()


class PrioritizedAlert(BaseModel):
    alert_id: int
    inventory_id: int
    prediction_id: int
    level: str
    state: str
    priority: int
    probability: float | None = None
    rationale: str


class RiskTriageState(TypedDict):
    context: RequestContext
    limit: int
    predictions: list[Prediction]
    alerts: list[Alert]
    prioritized_alerts: list[PrioritizedAlert]
    summary: str
    limitations: list[str]
    errors: list[str]


class RiskTriageResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    trace_id: str = Field(alias="traceId")
    correlation_id: str = Field(alias="correlationId")
    summary: str
    total_alerts: int
    prioritized_alerts: list[PrioritizedAlert]
    limitations: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)
    human_review_required: bool = True
    read_only: bool = True


class RiskTriageRequest(BaseModel):
    limit: int = Field(default=100, ge=1, le=100)


def _fetch_data_node(client: ApiClient, state: RiskTriageState) -> dict[str, object]:
    predictions: list[Prediction] = []
    alerts: list[Alert] = []
    errors: list[str] = []
    try:
        predictions = client.get_predictions(
            limit=state["limit"], context=state["context"]
        )
    except ApiError as error:
        errors.append(f"Predictions unavailable: {error}")
    try:
        alerts = client.get_alerts(limit=state["limit"], context=state["context"])
    except ApiError as error:
        errors.append(f"Alerts unavailable: {error}")
    return {"predictions": predictions, "alerts": alerts, "errors": errors}


def _prioritize_node(state: RiskTriageState) -> dict[str, object]:
    predictions = {prediction.id: prediction for prediction in state["predictions"]}
    priorities = {"CRITICA": 4, "MEDIA": 3, "INDETERMINADO": 2, "BAJA": 1}
    prioritized: list[PrioritizedAlert] = []
    for alert in state["alerts"]:
        prediction = predictions.get(alert.prediccion_id)
        priority = priorities.get(alert.nivel.value, 0)
        rationale = f"{alert.nivel.value} alert in state {alert.estado.value}."
        if prediction is not None:
            rationale += (
                f" Prediction probability is {prediction.probabilidad:.2f} "
                f"under {prediction.modelo_version}."
            )
        prioritized.append(
            PrioritizedAlert(
                alert_id=alert.id,
                inventory_id=alert.inventario_id,
                prediction_id=alert.prediccion_id,
                level=alert.nivel.value,
                state=alert.estado.value,
                priority=priority,
                probability=prediction.probabilidad if prediction else None,
                rationale=rationale,
            )
        )
    prioritized.sort(key=lambda item: (-item.priority, item.alert_id))
    return {"prioritized_alerts": prioritized}


def _summarize_node(state: RiskTriageState) -> dict[str, str]:
    count = len(state["prioritized_alerts"])
    if state["errors"]:
        summary = (
            f"{count} alert(s) prioritized with incomplete source data. "
            "Human review is required before any operational action."
        )
    else:
        summary = (
            f"{count} active alert(s) prioritized for human review. "
            "This assistant is read-only and makes no alert-state changes."
        )
    return {"summary": summary}


def build_risk_triage_graph(client: ApiClient):
    """Build a fresh, read-only graph bound to one client/run."""

    def fetch_data(state: RiskTriageState) -> dict[str, object]:
        return _fetch_data_node(client, state)

    builder = StateGraph(RiskTriageState)
    builder.add_node("fetch_data", fetch_data)
    builder.add_node("prioritize_alerts", _prioritize_node)
    builder.add_node("summarize", _summarize_node)
    builder.add_edge(START, "fetch_data")
    builder.add_edge("fetch_data", "prioritize_alerts")
    builder.add_edge("prioritize_alerts", "summarize")
    builder.add_edge("summarize", END)
    return builder.compile()


def invoke_risk_triage(
    client: ApiClient, *, context: RequestContext, limit: int = 100
) -> RiskTriageResponse:
    graph = build_risk_triage_graph(client)
    result = graph.invoke(
        {
            "context": context,
            "limit": limit,
            "predictions": [],
            "alerts": [],
            "prioritized_alerts": [],
            "summary": "",
            "limitations": [],
            "errors": [],
        }
    )
    return RiskTriageResponse(
        traceId=context.trace_id,
        correlationId=context.correlation_id,
        summary=result["summary"],
        total_alerts=len(result["prioritized_alerts"]),
        prioritized_alerts=result["prioritized_alerts"],
        limitations=result["limitations"],
        errors=result["errors"],
    )
