import os

from deeppharma_core import ApiClient, ApiClientConfig, RequestContext
from fastapi import APIRouter, Depends, FastAPI, HTTPException, Request
from fastapi.responses import PlainTextResponse

from .observability import TraceContextMiddleware, configure_logging
from .release_notes import ReleaseNotesRequest, invoke_release_notes
from .risk_triage import RiskTriageRequest, RiskTriageResponse, invoke_risk_triage

router = APIRouter(prefix="/api/v1/agents", tags=["agents"])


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


@router.get("/health", operation_id="agentsHealth")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/ready", operation_id="agentsReady")
def ready() -> dict[str, str]:
    return {"status": "ready"}


@router.post(
    "/risk-triage",
    response_model=RiskTriageResponse,
    operation_id="riskTriage",
)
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


@router.post(
    "/release-notes",
    response_class=PlainTextResponse,
    operation_id="releaseNotes",
    responses={200: {"content": {"text/plain": {}}}},
)
def release_notes(payload: ReleaseNotesRequest, request: Request) -> str:
    if os.getenv("RELEASE_NOTES_AGENT_ENABLED", "").lower() not in {"1", "true", "yes"}:
        raise HTTPException(status_code=404, detail="Release-notes agent is disabled")
    metadata = payload.metadata.model_copy(
        update={
            "trace_id": request.state.trace_id,
            "correlation_id": request.state.correlation_id,
        }
    )
    return invoke_release_notes(metadata)


app = FastAPI(
    title="DeepPharma Agents API",
    version="0.1.0",
    description="Versioned service boundary for human-reviewed LangGraph agents.",
)
configure_logging()
app.add_middleware(TraceContextMiddleware)
app.include_router(router)
