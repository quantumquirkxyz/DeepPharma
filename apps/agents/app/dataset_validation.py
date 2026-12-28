from __future__ import annotations

from typing import Any, Literal, TypedDict

from deeppharma_core import (
    ApiClient,
    ApiError,
    DatasetValidationIssue,
    DatasetValidationResult,
    RequestContext,
)
from deeppharma_core.models import JsonObject
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, ConfigDict, Field

MUTATING_OPERATIONS: frozenset[str] = frozenset({"POST /api/v1/datasets/validate"})
READ_ONLY_OPERATIONS: frozenset[str] = frozenset()
APPROVAL_TOKEN = "APPROVE_DATASET_VALIDATION"
ActionStatus = Literal["PROPOSED", "PERSISTED"]


class DatasetValidationState(TypedDict):
    context: RequestContext
    version: str
    fuente: str
    registros: list[JsonObject]
    idempotency_key: str
    approval_token: str | None
    result: DatasetValidationResult | None
    row_error_explanations: list[str]
    summary: str
    error: str | None
    action_status: ActionStatus


class DatasetValidationRequest(BaseModel):
    version: str = Field(min_length=1, max_length=80)
    fuente: str = Field(min_length=1, max_length=200)
    registros: list[dict[str, Any]]
    idempotency_key: str = Field(
        min_length=1,
        max_length=160,
        description="Required for the approval follow-up that persists a dataset record.",
    )
    approval_token: str | None = Field(
        default=None,
        min_length=1,
        max_length=80,
        description=(
            "Omit on the first invocation to receive a proposal. Repeat the request "
            f"with {APPROVAL_TOKEN!r} to approve persistence."
        ),
    )


class RowErrorExplanation(BaseModel):
    fila: int
    codigo: str
    mensaje: str
    explicacion: str


class DatasetValidationResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    trace_id: str = Field(alias="traceId")
    correlation_id: str = Field(alias="correlationId")
    dataset_id: int | None = None
    estado: str
    registros: int
    errores: list[DatasetValidationIssue]
    row_error_explanations: list[RowErrorExplanation] = Field(
        default_factory=list, alias="rowErrorExplanations"
    )
    limitaciones: list[str] = Field(default_factory=list)
    summary: str
    action_status: ActionStatus = Field(alias="actionStatus")
    human_review_required: bool = True
    inventory_mutated: bool = False


def _explain_issue(issue: DatasetValidationIssue) -> str:
    explanations = {
        "MISSING_FIELD": "Complete the required fields in this row before submitting it again.",
        "INVALID_TYPE": "Use JSON integers for medication, center, and stock values.",
        "NEGATIVE_STOCK": "Provide zero or a positive stock quantity.",
        "UNKNOWN_MEDICINE": "Use a medicamento_id present in the catalog.",
        "UNKNOWN_CENTER": "Use a centro_salud_id within the authorized scope.",
        "DUPLICATE_KEY": "Keep only one row for each medicamento_id and centro_salud_id pair.",
    }
    return explanations.get(
        issue.codigo, "Review this row against the dataset validation contract."
    )


def _validate_node(
    client: ApiClient, state: DatasetValidationState
) -> dict[str, object]:
    try:
        result = client.validate_dataset(
            version=state["version"],
            fuente=state["fuente"],
            registros=state["registros"],
            context=state["context"],
            idempotency_key=state["idempotency_key"],
        )
    except ApiError as error:
        return {"error": str(error)}
    explanations = [
        f"Row {issue.fila}: {issue.mensaje} {_explain_issue(issue)}"
        for issue in result.errores
    ]
    return {"result": result, "row_error_explanations": explanations}


def _propose_node(state: DatasetValidationState) -> dict[str, object]:
    if state["approval_token"] is None:
        return {
            "action_status": "PROPOSED",
            "summary": (
                "Dataset validation was proposed but not persisted. Review this "
                f"action and repeat the request with {APPROVAL_TOKEN!r} to approve it."
            ),
        }
    if state["approval_token"] != APPROVAL_TOKEN:
        return {
            "error": "Invalid approval token; dataset validation was not persisted.",
            "action_status": "PROPOSED",
        }
    return {"action_status": "PERSISTED"}


def _summarize_node(state: DatasetValidationState) -> dict[str, str]:
    result = state["result"]
    if result is None:
        if state["error"]:
            return {"summary": state["error"]}
        if state["summary"]:
            return {"summary": state["summary"]}
        return {
            "summary": (
                "Dataset validation was proposed but not persisted. Repeat with the "
                f"{APPROVAL_TOKEN!r} approval token to persist it."
            )
        }
    if result.errores:
        return {
            "summary": (
                f"Dataset {result.estado} with {len(result.errores)} row-level error(s). "
                "Human review is required before resubmission."
            )
        }
    return {
        "summary": (
            f"Dataset {result.estado} with {result.registros} row(s). "
            "Human review is required before operational use."
        )
    }


def build_dataset_validation_graph(client: ApiClient):
    """Build a graph bound to one client and one explicit validation request."""

    def propose(state: DatasetValidationState) -> dict[str, object]:
        return _propose_node(state)

    def validate(state: DatasetValidationState) -> dict[str, object]:
        return _validate_node(client, state)

    builder = StateGraph(DatasetValidationState)
    builder.add_node("propose", propose)
    builder.add_node("validate_dataset", validate)
    builder.add_node("summarize", _summarize_node)
    builder.add_edge(START, "propose")
    builder.add_conditional_edges(
        "propose",
        lambda state: (
            "validate_dataset"
            if state["approval_token"] == APPROVAL_TOKEN
            else "summarize"
        ),
    )
    builder.add_edge("validate_dataset", "summarize")
    builder.add_edge("summarize", END)
    return builder.compile()


def invoke_dataset_validation(
    client: ApiClient,
    *,
    context: RequestContext,
    payload: DatasetValidationRequest,
) -> DatasetValidationResponse:
    graph = build_dataset_validation_graph(client)
    result = graph.invoke(
        {
            "context": context,
            "version": payload.version,
            "fuente": payload.fuente,
            "registros": payload.registros,
            "idempotency_key": payload.idempotency_key,
            "approval_token": payload.approval_token,
            "result": None,
            "row_error_explanations": [],
            "summary": "",
            "error": None,
            "action_status": "PROPOSED",
        },
        config={
            "metadata": {
                "deeppharma.trace_id": context.trace_id,
                "deeppharma.correlation_id": context.correlation_id,
                "deeppharma.graph": "dataset-validation",
            }
        },
    )
    validation = result["result"]
    if validation is None:
        if payload.approval_token == APPROVAL_TOKEN and result["error"]:
            raise ApiError(502, result["error"])
        return DatasetValidationResponse(
            traceId=context.trace_id,
            correlationId=context.correlation_id,
            estado="PENDIENTE_APROBACION",
            registros=len(payload.registros),
            errores=[],
            limitaciones=[],
            summary=result["summary"],
            actionStatus=result["action_status"],
        )
    row_explanations = [
        RowErrorExplanation(
            fila=issue.fila,
            codigo=issue.codigo,
            mensaje=issue.mensaje,
            explicacion=_explain_issue(issue),
        )
        for issue in validation.errores
    ]
    return DatasetValidationResponse(
        traceId=context.trace_id,
        correlationId=context.correlation_id,
        dataset_id=validation.dataset_id,
        estado=validation.estado,
        registros=validation.registros,
        errores=validation.errores,
        rowErrorExplanations=row_explanations,
        limitaciones=validation.limitaciones,
        summary=result["summary"],
        actionStatus=result["action_status"],
    )
