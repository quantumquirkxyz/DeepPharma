import os
from uuid import uuid4

from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import HTTPException, RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import text

from .admin import router as admin_router
from .auth import token_response
from .catalog import router as catalog_router
from .data_pipeline import pipeline_router
from .database import engine, get_db
from .datasets import router as datasets_router
from .integrations import integrations_router
from .inventory import router as inventory_router
from .jobs_api import router as jobs_router
from .ml_pipeline import ml_pipeline_router
from .observability import HealthChecks, ObservabilityMiddleware, readiness_payload
from .promotion import router as promotion_router
from .reports import router as reports_router
from .risk import router as risk_router
from .security_hardening import SecurityHardeningMiddleware, SecurityHardeningSettings

app = FastAPI(
    title="DeepPharma API",
    version="0.1.0",
    description="Tracer bullet API for inventory and prediction workflows.",
)

allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")
health_checks = HealthChecks()
health_checks.register("database", lambda: _database_check())


def _database_check() -> bool:
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    return True


app.add_middleware(ObservabilityMiddleware)
if os.getenv("ENABLE_SECURITY_HARDENING", "false").lower() in {"1", "true", "yes"}:
    app.add_middleware(
        SecurityHardeningMiddleware, settings=SecurityHardeningSettings.from_env()
    )


@app.middleware("http")
async def trace_requests(request: Request, call_next):
    trace_id = request.headers.get("X-Trace-Id") or str(uuid4())
    request.state.trace_id = trace_id
    response = await call_next(request)
    response.headers["X-Trace-Id"] = trace_id
    return response


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError):
    trace_id = getattr(request.state, "trace_id", str(uuid4()))
    return JSONResponse(
        status_code=422,
        content={
            "code": "VALIDATION_ERROR",
            "message": "Entrada inválida",
            "details": [],
            "traceId": trace_id,
        },
    )


@app.exception_handler(HTTPException)
async def http_error(request: Request, exc: HTTPException):
    trace_id = getattr(request.state, "trace_id", str(uuid4()))
    detail = exc.detail if isinstance(exc.detail, str) else "Solicitud rechazada"
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "code": "HTTP_ERROR",
            "message": detail,
            "details": [],
            "traceId": trace_id,
        },
        headers=exc.headers,
    )


app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["*"],
)

app.include_router(inventory_router)
app.include_router(catalog_router)
app.include_router(reports_router)
app.include_router(risk_router)
app.include_router(datasets_router)
app.include_router(promotion_router)
app.include_router(pipeline_router)
app.include_router(integrations_router)
app.include_router(admin_router)
app.include_router(ml_pipeline_router)
app.include_router(jobs_router)


@app.post("/token", tags=["auth"])
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db=Depends(get_db),
) -> dict[str, str]:
    return token_response(form_data, db)


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok", "service": "deeppharma-api"}


@app.get("/ready", tags=["system"])
@app.get("/health/readiness", tags=["system"])
def readiness() -> JSONResponse:
    payload, status_code = readiness_payload(health_checks)
    return JSONResponse(payload, status_code=status_code)
