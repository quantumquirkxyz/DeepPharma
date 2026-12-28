from fastapi import APIRouter, FastAPI

router = APIRouter(prefix="/api/v1/agents", tags=["agents"])


@router.get("/health", operation_id="agentsHealth")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/ready", operation_id="agentsReady")
def ready() -> dict[str, str]:
    return {"status": "ready"}


app = FastAPI(
    title="DeepPharma Agents API",
    version="0.1.0",
    description="Versioned service boundary for human-reviewed LangGraph agents.",
)
app.include_router(router)
