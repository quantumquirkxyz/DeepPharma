import logging
import os
from typing import Any
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.exceptions import HTTPException, RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response

from .api.routers.auth import router as auth_router
from .api.routers.inventory import router as inventory_router
from .catalog import router as catalog_router
from .data_pipeline import pipeline_router
from .database import SessionLocal
from .datasets import router as datasets_router
from .jobs_api import router as jobs_router
from .ml_pipeline import ml_pipeline_router
from .observability import SecurityObserver
from .promotion_platform import create_promotion_router, promotion_platform_enabled
from .readiness import database_is_usable
from .risk import router as risk_router
from .schemas import ErrorResponse
from .security_hardening import AccessDeniedRecorder, SecurityHardeningMiddleware

logger = logging.getLogger("deeppharma.api")

app = FastAPI(
    title="DeepPharma API",
    version="0.1.0",
    description="Tracer bullet API for inventory and prediction workflows.",
)


def _openapi_errors() -> dict[int | str, dict[str, Any]]:
    return {
        code: {"model": ErrorResponse}
        for code in (400, 401, 403, 404, 409, 422, 429, 500)
    }


def _parse_allowed_origins(value: str) -> list[str]:
    """Return the explicitly configured CORS origins in stable order."""
    origins: list[str] = []
    seen: set[str] = set()
    for origin in value.split(","):
        normalized = origin.strip()
        if normalized and normalized not in seen:
            origins.append(normalized)
            seen.add(normalized)
    return origins


allowed_origins = _parse_allowed_origins(
    os.getenv(
        "ALLOWED_ORIGINS",
        "http://localhost:3000,http://127.0.0.1:3000",
    )
)


def _error_code(status_code: int) -> str:
    return {
        401: "AUTHENTICATION_REQUIRED",
        403: "AUTHORIZATION_DENIED",
        404: "RESOURCE_NOT_FOUND",
        409: "CONFLICT",
        422: "VALIDATION_ERROR",
        429: "RATE_LIMITED",
    }.get(status_code, "REQUEST_REJECTED" if status_code < 500 else "INTERNAL_ERROR")


@app.middleware("http")
async def trace_requests(request: Request, call_next):
    trace_id = request.headers.get("X-Trace-Id") or str(uuid4())
    correlation_id = request.headers.get("X-Correlation-Id") or str(uuid4())
    request.state.trace_id = trace_id
    request.state.correlation_id = correlation_id
    logger.info(
        "api.request.started",
        extra={
            "service": "api",
            "trace_id": trace_id,
            "correlation_id": correlation_id,
            "event": "request.started",
        },
    )
    response = await call_next(request)
    response.headers["X-Trace-Id"] = trace_id
    response.headers["X-Correlation-Id"] = correlation_id
    logger.info(
        "api.request.completed",
        extra={
            "service": "api",
            "trace_id": trace_id,
            "correlation_id": correlation_id,
            "event": "request.completed",
            "status_code": response.status_code,
        },
    )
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
            "code": _error_code(exc.status_code),
            "message": detail,
            "details": [],
            "traceId": trace_id,
        },
        headers=exc.headers,
    )


@app.exception_handler(Exception)
async def unexpected_error(request: Request, exc: Exception):
    trace_id = getattr(request.state, "trace_id", str(uuid4()))
    return JSONResponse(
        status_code=500,
        content={
            "code": "INTERNAL_ERROR",
            "message": "No se pudo completar la solicitud",
            "details": [],
            "traceId": trace_id,
        },
    )


app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["*"],
)

_access_denied_recorder = AccessDeniedRecorder(session_factory=SessionLocal)
security_observer = SecurityObserver()
app.add_middleware(
    SecurityHardeningMiddleware,
    recorder=_access_denied_recorder,
    observer=security_observer,
)

app.include_router(auth_router)
app.include_router(inventory_router)
app.include_router(catalog_router)
app.include_router(risk_router)
app.include_router(datasets_router)
app.include_router(pipeline_router)
app.include_router(ml_pipeline_router)
app.include_router(jobs_router)
if promotion_platform_enabled():
    app.include_router(create_promotion_router())


@app.get("/api/v1/health", tags=["system"], responses=_openapi_errors())
def health() -> dict[str, str]:
    return {"status": "ok", "service": "deeppharma-api"}


def readiness(request: Request, response: Response) -> dict[str, object]:
    """Report whether the API can reach its configured database."""
    if not database_is_usable():
        response.status_code = 503
        return {
            "code": "READINESS_FAILED",
            "message": "Service dependencies unavailable",
            "details": [],
            "traceId": request.state.trace_id,
        }
    return {"status": "ok", "service": "deeppharma-api"}


def legacy_health(response: Response) -> dict[str, str]:
    """Compatibility alias; clients must migrate to /api/v1/health."""
    response.headers["Deprecation"] = "true"
    response.headers["Link"] = "</api/v1/health>; rel=successor-version"
    return {"status": "ok", "service": "deeppharma-api"}


app.add_api_route(
    "/health", legacy_health, methods=["GET"], tags=["system"], include_in_schema=False
)
app.add_api_route(
    "/ready",
    readiness,
    methods=["GET"],
    tags=["system"],
    responses={503: {"model": ErrorResponse}},
)
app.add_api_route(
    "/health/readiness",
    readiness,
    methods=["GET"],
    tags=["system"],
    responses={503: {"model": ErrorResponse}},
)

_base_openapi = app.openapi


def _contract_openapi() -> dict[str, Any]:
    document = _base_openapi()
    error_schema = {"$ref": "#/components/schemas/ErrorResponse"}
    for path in document["paths"].values():
        for operation in path.values():
            if isinstance(operation, dict) and "responses" in operation:
                operation["responses"].update(
                    {
                        str(code): {
                            "description": "Structured API error",
                            "content": {"application/json": {"schema": error_schema}},
                        }
                        for code in (400, 401, 403, 404, 409, 422, 429, 500)
                    }
                )
    return document


app.openapi = _contract_openapi  # type: ignore[method-assign]
