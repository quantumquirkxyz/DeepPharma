import os

from deeppharma_core import ApiClient, ApiClientConfig, RequestContext
from fastapi import APIRouter, Depends, FastAPI, HTTPException, Request

from .dataset_validation import (
    DatasetValidationRequest,
    DatasetValidationResponse,
    invoke_dataset_validation,
)
from .observability import TraceContextMiddleware, configure_logging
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
    "/dataset-validation",
    response_model=DatasetValidationResponse,
    operation_id="datasetValidation",
)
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


app = FastAPI(
    title="DeepPharma Agents API",
    version="0.1.0",
    description="Versioned service boundary for human-reviewed LangGraph agents.",
)
configure_logging()
app.add_middleware(TraceContextMiddleware)
app.include_router(router)
