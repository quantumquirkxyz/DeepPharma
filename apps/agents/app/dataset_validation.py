from __future__ import annotations

from collections.abc import Callable
from copy import deepcopy
from dataclasses import dataclass
from threading import Lock
from time import monotonic
from typing import Any, Literal, TypedDict
from uuid import UUID, uuid4

from deeppharma_core import (
    ApiClient,
    ApiError,
    DatasetValidationIssue,
    DatasetValidationResult,
    RequestContext,
)
from deeppharma_core.models import JsonObject
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, ConfigDict, Field, model_validator

MUTATING_OPERATIONS: frozenset[str] = frozenset({"POST /api/v1/datasets/validate"})
READ_ONLY_OPERATIONS: frozenset[str] = frozenset()
PROPOSAL_TTL_SECONDS = 300
ActionStatus = Literal["PROPOSED", "PERSISTED", "REJECTED"]


@dataclass(frozen=True)
class DatasetProposal:
    version: str
    fuente: str
    registros: list[JsonObject]
    idempotency_key: str
    expires_at: float


class DatasetProposalStore:
    """Short-lived, process-local proposal state shared across invocations."""

    def __init__(
        self,
        *,
        ttl_seconds: int = PROPOSAL_TTL_SECONDS,
        clock: Callable[[], float] = monotonic,
    ) -> None:
        self._ttl_seconds = ttl_seconds
        self._clock = clock
        self._proposals: dict[UUID, DatasetProposal] = {}
        self._lock = Lock()

    def create(
        self,
        *,
        version: str,
        fuente: str,
        registros: list[JsonObject],
        idempotency_key: str,
    ) -> UUID:
        with self._lock:
            self._cleanup_locked()
            proposal_id = uuid4()
            self._proposals[proposal_id] = DatasetProposal(
                version=version,
                fuente=fuente,
                registros=deepcopy(registros),
                idempotency_key=idempotency_key,
                expires_at=self._clock() + self._ttl_seconds,
            )
            return proposal_id

    def claim(
        self,
        *,
        proposal_id: UUID,
        version: str,
        fuente: str,
        registros: list[JsonObject],
        idempotency_key: str,
    ) -> bool:
        """Atomically validate and consume a proposal for one persistence attempt."""
        with self._lock:
            self._cleanup_locked()
            proposal = self._proposals.get(proposal_id)
            if proposal is None or (
                proposal.version != version
                or proposal.fuente != fuente
                or proposal.registros != registros
                or proposal.idempotency_key != idempotency_key
            ):
                return False
            del self._proposals[proposal_id]
            return True

    def clear(self) -> None:
        with self._lock:
            self._proposals.clear()

    def _cleanup_locked(self) -> None:
        now = self._clock()
        expired = [
            proposal_id
            for proposal_id, proposal in self._proposals.items()
            if proposal.expires_at <= now
        ]
        for proposal_id in expired:
            del self._proposals[proposal_id]


PROPOSAL_STORE = DatasetProposalStore()


class DatasetValidationState(TypedDict):
    context: RequestContext
    version: str
    fuente: str
    registros: list[JsonObject]
    idempotency_key: str
    proposal_id: UUID | None
    approval: bool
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
        description="Must be repeated exactly on the approval invocation.",
    )
    proposal_id: UUID | None = Field(
        default=None,
        description="Proposal identifier returned by the first invocation.",
    )
    approval: bool = Field(
        default=False,
        description="Set true, together with proposal_id, to approve the proposal.",
    )

    @model_validator(mode="after")
    def validate_invocation_shape(self) -> DatasetValidationRequest:
        if self.approval != (self.proposal_id is not None):
            raise ValueError(
                "proposal_id and approval=true are required together for approval"
            )
        return self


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
    proposal_id: UUID | None = Field(default=None, alias="proposalId")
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
    if not state["approval"]:
        proposal_id = PROPOSAL_STORE.create(
            version=state["version"],
            fuente=state["fuente"],
            registros=state["registros"],
            idempotency_key=state["idempotency_key"],
        )
        return {
            "action_status": "PROPOSED",
            "proposal_id": proposal_id,
            "summary": (
                "Dataset validation was proposed but not persisted. Review this "
                "action and repeat the request with the proposal_id and approval=true "
                "to approve it."
            ),
        }
    if state["proposal_id"] is None or not PROPOSAL_STORE.claim(
        proposal_id=state["proposal_id"],
        version=state["version"],
        fuente=state["fuente"],
        registros=state["registros"],
        idempotency_key=state["idempotency_key"],
    ):
        return {
            "error": (
                "Approval rejected; the proposal is unknown, expired, or its "
                "payload does not match."
            ),
            "action_status": "REJECTED",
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
                "proposal_id and approval=true to persist it."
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
            "validate_dataset" if state["action_status"] == "PERSISTED" else "summarize"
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
            "proposal_id": payload.proposal_id,
            "approval": payload.approval,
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
        if (
            payload.approval
            and result["action_status"] == "PERSISTED"
            and result["error"]
        ):
            raise ApiError(502, result["error"])
        return DatasetValidationResponse(
            traceId=context.trace_id,
            correlationId=context.correlation_id,
            estado=(
                "APROBACION_RECHAZADA"
                if result["action_status"] == "REJECTED"
                else "PENDIENTE_APROBACION"
            ),
            registros=len(payload.registros),
            errores=[],
            limitaciones=[],
            summary=result["summary"],
            actionStatus=result["action_status"],
            proposalId=result["proposal_id"],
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
        proposalId=result["proposal_id"],
    )
