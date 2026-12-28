import os

from deeppharma_core import ApiClient, ApiClientConfig, RequestContext
from fastapi import APIRouter, Depends, FastAPI, HTTPException, Request
from fastapi.responses import PlainTextResponse

from .dataset_validation import (
    DatasetValidationRequest,
    DatasetValidationResponse,
    invoke_dataset_validation,
)
from .observability import TraceContextMiddleware, configure_logging
from .release_notes import ReleaseNotesRequest, invoke_release_notes
from .risk_triage import RiskTriageRequest, RiskTriageResponse, invoke_risk_triage


def get_api_client(request: Request) -> ApiClient:
    authorization = request.headers.get("Authorization", "")
    if not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Bearer token required")
    return ApiClient(
        ApiClientConfig(
            base_url=os.getenv("API_BASE_URL", "http://localhost:8000"),
            access_token=authorization[7:].strip(),
        )
    )


def health() -> dict[str, str]:
    return {"status": "ok"}


def ready() -> dict[str, str]:
    return {"status": "ready"}


def risk_triage(
    payload: RiskTriageRequest,
    request: Request,
    client: ApiClient = Depends(get_api_client),
) -> RiskTriageResponse:
    context = RequestContext(
        trace_id=request.state.trace_id,
        correlation_id=request.state.correlation_id,
    )
    try:
        return invoke_risk_triage(client, context=context, limit=payload.limit)
    finally:
        client.close()


def release_notes(payload: ReleaseNotesRequest, request: Request) -> str:
    metadata = payload.metadata.model_copy(
        update={
            "trace_id": request.state.trace_id,
            "correlation_id": request.state.correlation_id,
        }
    )
    return invoke_release_notes(metadata)


def _release_notes_agent_enabled() -> bool:
    return os.getenv("RELEASE_NOTES_AGENT_ENABLED", "").lower() in {
        "1",
        "true",
        "yes",
    }


def create_app() -> FastAPI:
    """Construct the service with optional routes resolved at startup."""

    router = APIRouter(prefix="/api/v1/agents", tags=["agents"])
    router.add_api_route(
        "/health", health, methods=["GET"], operation_id="agentsHealth"
    )
    router.add_api_route("/ready", ready, methods=["GET"], operation_id="agentsReady")
    router.add_api_route(
        "/risk-triage",
        risk_triage,
        methods=["POST"],
        response_model=RiskTriageResponse,
        operation_id="riskTriage",
    )
    router.add_api_route(
        "/dataset-validation",
        dataset_validation,
        methods=["POST"],
        response_model=DatasetValidationResponse,
        operation_id="datasetValidation",
    )
    if _release_notes_agent_enabled():
        router.add_api_route(
            "/release-notes",
            release_notes,
            methods=["POST"],
            response_class=PlainTextResponse,
            operation_id="releaseNotes",
            responses={200: {"content": {"text/plain": {}}}},
        )

    service = FastAPI(
        title="DeepPharma Agents API",
        version="0.1.0",
        description="Versioned service boundary for human-reviewed LangGraph agents.",
    )
    configure_logging()
    service.add_middleware(TraceContextMiddleware)
    service.include_router(router)
    return service


def dataset_validation(
    payload: DatasetValidationRequest,
    request: Request,
    client: ApiClient = Depends(get_api_client),
) -> DatasetValidationResponse:
    context = RequestContext(
        trace_id=request.state.trace_id,
        correlation_id=request.state.correlation_id,
    )
    try:
        return invoke_dataset_validation(client, context=context, payload=payload)
    finally:
        client.close()


app = create_app()
