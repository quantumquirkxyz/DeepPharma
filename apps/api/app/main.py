import os
from uuid import uuid4

from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import HTTPException, RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm

from .auth import token_response
from .catalog import router as catalog_router
from .database import get_db
from .datasets import router as datasets_router
from .inventory import router as inventory_router
from .risk import router as risk_router

app = FastAPI(
    title="DeepPharma API",
    version="0.1.0",
    description="Tracer bullet API for inventory and prediction workflows.",
)

allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")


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

app.include_router(inventory_router)
app.include_router(catalog_router)
app.include_router(risk_router)
app.include_router(datasets_router)


@app.post("/token", tags=["auth"])
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db=Depends(get_db),
) -> dict[str, str]:
    return token_response(form_data, db)


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok", "service": "deeppharma-api"}
