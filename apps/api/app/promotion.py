from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from typing import Any, TypedDict
from uuid import uuid4

from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from .auth import authorized_center_ids, require_scope
from .database import get_db
from .models import PromotionRun, Usuario

router = APIRouter(prefix="/api/v1/promotions", tags=["promotions"])


class PromotionState(TypedDict, total=False):
    run_id: str
    trace_id: str
    model_version: str
    dataset_version: str
    input_data: dict[str, Any]
    status: str
    origin: str
    reason: str | None
    metrics: dict[str, float]
    validation_errors: list[str]
    decision: str
    explanation: dict[str, Any]
    history: list[dict[str, Any]]


class PromotionStart(BaseModel):
    model_config = ConfigDict(extra="allow")

    model_version: str = Field(min_length=1, max_length=120)
    dataset_version: str = Field(min_length=1, max_length=120)
    metrics: dict[str, float] = Field(default_factory=dict)
    required_columns: list[str] = Field(default_factory=list)
    available_columns: list[str] = Field(default_factory=list)
    records: list[dict[str, Any]] = Field(default_factory=list)
    model_available: bool = True
    fallback_enabled: bool = False
    fallback_approved: bool = False
    primary_metric: str = "accuracy"
    minimum_metric: float = 0.8
    influential_variables: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)


class HumanDecision(BaseModel):
    approved: bool | None = None
    reason: str = Field(min_length=1, max_length=500)


class RollbackRequest(BaseModel):
    reason: str = Field(min_length=1, max_length=500)


class PromotionPublish(BaseModel):
    reason: str = Field(min_length=1, max_length=500)


def _event(
    state: PromotionState, node: str, status_value: str, detail: str | None = None
) -> list[dict[str, Any]]:
    history = list(state.get("history", []))
    event = {
        "at": datetime.now(UTC).isoformat(),
        "node": node,
        "status": status_value,
        "detail": detail,
        "trace_id": state["trace_id"],
    }
    event["previous_hash"] = history[-1].get("event_hash") if history else None
    event["event_hash"] = hashlib.sha256(
        json.dumps(
            {key: value for key, value in event.items() if key != "event_hash"},
            sort_keys=True,
            separators=(",", ":"),
        ).encode()
    ).hexdigest()
    return [*history, event]


def validate_node(state: PromotionState) -> dict[str, Any]:
    data = state["input_data"]
    errors: list[str] = []
    required = set(data.get("required_columns", []))
    available = set(data.get("available_columns", []))
    if required - available:
        errors.append(
            "missing_required_columns:" + ",".join(sorted(required - available))
        )
    if not data.get("model_version") or not data.get("dataset_version"):
        errors.append("model_and_dataset_versions_are_required")
    if data.get("records") and any(
        not isinstance(row, dict) for row in data["records"]
    ):
        errors.append("records_must_be_objects")
    if data.get("force_validation_failure"):
        errors.append("validation_forced_by_request")
    if errors:
        return {
            "validation_errors": errors,
            "status": "RECHAZADO",
            "decision": "RECHAZAR",
            "reason": ";".join(errors),
            "history": _event(state, "validation", "RECHAZADO", ";".join(errors)),
        }
    return {"validation_errors": [], "history": _event(state, "validation", "VALIDADO")}


def evaluation_node(state: PromotionState) -> dict[str, Any]:
    if state.get("decision") == "RECHAZAR":
        return {}
    data = state["input_data"]
    if not data.get("model_available", True):
        if not (data.get("fallback_enabled") and data.get("fallback_approved")):
            reason = "modelo_no_disponible_y_fallback_no_configurado"
            return {
                "status": "BLOQUEADO",
                "decision": "RECHAZAR",
                "reason": reason,
                "history": _event(state, "evaluation", "BLOQUEADO", reason),
            }
        origin = "FALLBACK_DETERMINISTA"
        metrics = {"baseline": 1.0}
        reason = "modelo_no_disponible;baseline-rules-1"
    else:
        origin = "MODELO_ML"
        metrics = {key: float(value) for key, value in data.get("metrics", {}).items()}
        primary = data.get("primary_metric", "accuracy")
        if primary not in metrics:
            reason = f"metric_missing:{primary}"
            return {
                "status": "RECHAZADO",
                "decision": "RECHAZAR",
                "reason": reason,
                "history": _event(state, "evaluation", "RECHAZADO", reason),
            }
        if metrics[primary] < float(data.get("minimum_metric", 0.8)):
            reason = f"metric_below_threshold:{primary}"
            return {
                "status": "RECHAZADO",
                "decision": "RECHAZAR",
                "reason": reason,
                "metrics": metrics,
                "history": _event(state, "evaluation", "RECHAZADO", reason),
            }
        reason = "evaluation_completed"
    explanation = {
        "method": "operational-feature-summary",
        "influential_variables": data.get("influential_variables", []),
        "limitations": data.get("limitations", [])
        + ["explanation_is_not_causal", "human_review_required"],
        "model_version": state["model_version"],
        "dataset_version": state["dataset_version"],
    }
    return {
        "origin": origin,
        "metrics": metrics,
        "explanation": explanation,
        "history": _event(state, "evaluation", "EVALUADO", reason),
    }


def decision_node(state: PromotionState) -> dict[str, Any]:
    if state.get("decision") == "RECHAZAR":
        return {}
    reason = (
        "fallback_requires_human_review"
        if state.get("origin") == "FALLBACK_DETERMINISTA"
        else "evaluation_requires_human_review"
    )
    return {
        "status": "PENDIENTE_REVISION",
        "decision": "REVISAR",
        "reason": reason,
        "history": _event(state, "decision", "PENDIENTE_REVISION", reason),
    }


def review_route(state: PromotionState) -> str:
    return "rejected" if state.get("decision") == "RECHAZAR" else "review"


def build_promotion_graph():
    graph = StateGraph(PromotionState)
    graph.add_node("validation", validate_node)
    graph.add_node("evaluation", evaluation_node)
    graph.add_node("decision", decision_node)
    graph.add_edge(START, "validation")
    graph.add_edge("validation", "evaluation")
    graph.add_edge("evaluation", "decision")
    graph.add_edge("decision", END)
    return graph.compile()


promotion_graph = build_promotion_graph()


def _serialize(run: PromotionRun) -> dict[str, Any]:
    return {
        "run_id": run.id,
        "trace_id": run.trace_id,
        "model_version": run.model_version,
        "dataset_version": run.dataset_version,
        "status": run.status,
        "origin": run.origin,
        "actor": run.actor,
        "reason": run.reason,
        "result": run.result,
        "history": run.history,
        "created_at": run.created_at.isoformat() if run.created_at else None,
        "updated_at": run.updated_at.isoformat() if run.updated_at else None,
    }


def _run_center_ids(run: PromotionRun) -> set[int]:
    records = (run.input_data or {}).get("records", [])
    return {
        record["centro_salud_id"]
        for record in records
        if isinstance(record, dict) and isinstance(record.get("centro_salud_id"), int)
    }


def _can_access_run(run: PromotionRun, user: Usuario) -> bool:
    centers = _run_center_ids(run)
    return (
        run.actor == user.username
        if not centers
        else centers.issubset(authorized_center_ids(user))
    )


def _get_scoped_run(run_id: str, db: Session, user: Usuario) -> PromotionRun:
    run = _get_run(run_id, db)
    if not _can_access_run(run, user):
        raise HTTPException(
            status_code=404, detail="Corrida de promoción no encontrada"
        )
    return run


def _fingerprint(payload: BaseModel) -> str:
    return hashlib.sha256(
        json.dumps(
            payload.model_dump(mode="json"), sort_keys=True, separators=(",", ":")
        ).encode()
    ).hexdigest()


def _idempotent_run(
    db: Session,
    key: str | None,
    user: Usuario,
    scope: set[int],
    fingerprint: str,
    operation: str,
) -> PromotionRun | None:
    if not key:
        return None
    if len(key) > 160:
        raise HTTPException(status_code=422, detail="Idempotency-Key inválida")
    for run in db.scalars(select(PromotionRun)).all():
        security = (run.input_data or {}).get("_security", {})
        if security.get("idempotency_key") != key:
            continue
        if (
            security.get("fingerprint") != fingerprint
            or security.get("user_id") != user.id
            or security.get("scope") != sorted(scope)
            or security.get("operation") != operation
        ):
            raise HTTPException(
                status_code=409,
                detail="Idempotency-Key ya usada para otra operación o ámbito",
            )
        return run
    return None


def _append_event(
    run: PromotionRun, node: str, status_value: str, detail: str, actor: str
) -> None:
    history = list(run.history or [])
    event = {
        "at": datetime.now(UTC).isoformat(),
        "node": node,
        "status": status_value,
        "detail": detail,
        "trace_id": run.trace_id,
        "actor": actor,
        "previous_hash": history[-1].get("event_hash") if history else None,
    }
    event["event_hash"] = hashlib.sha256(
        json.dumps(
            {key: value for key, value in event.items() if key != "event_hash"},
            sort_keys=True,
            separators=(",", ":"),
        ).encode()
    ).hexdigest()
    run.history = [*history, event]


def _validate_actor(user: Usuario) -> None:
    if not user.username or not user.activo:
        raise HTTPException(status_code=403, detail="Actor no válido")


def _persist_state(run: PromotionRun, state: PromotionState, db: Session) -> None:
    run.status = state.get("status", "INICIADO")
    run.origin = state.get("origin", "MODELO_ML")
    run.reason = state.get("reason")
    run.result = {
        "metrics": state.get("metrics", {}),
        "explanation": state.get("explanation", {}),
        "validation_errors": state.get("validation_errors", []),
        "decision": state.get("decision"),
    }
    run.history = state.get("history", [])
    db.add(run)
    db.commit()
    db.refresh(run)


def _get_run(run_id: str, db: Session) -> PromotionRun:
    run = db.get(PromotionRun, run_id)
    if run is None:
        raise HTTPException(
            status_code=404, detail="Corrida de promoción no encontrada"
        )
    return run


@router.post("/runs", status_code=status.HTTP_201_CREATED)
def start_promotion(
    payload: PromotionStart,
    request: Request,
    db: Session = Depends(get_db),
    user: Usuario = Depends(require_scope("inventory:read")),
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
) -> dict[str, Any]:
    _validate_actor(user)
    scope = authorized_center_ids(user)
    requested_centers = {
        record.get("centro_salud_id")
        for record in payload.records
        if isinstance(record, dict) and record.get("centro_salud_id") is not None
    }
    if any(
        type(center_id) is not int or center_id <= 0 for center_id in requested_centers
    ):
        raise HTTPException(status_code=422, detail="centro_salud_id inválido")
    if not requested_centers.issubset(scope):
        raise HTTPException(
            status_code=403, detail="Centro fuera del ámbito autorizado"
        )
    fingerprint = _fingerprint(payload)
    existing = _idempotent_run(db, idempotency_key, user, scope, fingerprint, "start")
    if existing is not None:
        return _serialize(existing)
    run_id = str(uuid4())
    trace_id = getattr(request.state, "trace_id", str(uuid4()))
    input_data = payload.model_dump()
    if idempotency_key:
        input_data["_security"] = {
            "idempotency_key": idempotency_key,
            "fingerprint": fingerprint,
            "user_id": user.id,
            "scope": sorted(scope),
            "operation": "start",
        }
    state: PromotionState = {
        "run_id": run_id,
        "trace_id": trace_id,
        "model_version": payload.model_version,
        "dataset_version": payload.dataset_version,
        "input_data": input_data,
        "status": "INICIADO",
        "origin": "MODELO_ML",
        "history": [],
    }
    run = PromotionRun(
        id=run_id,
        model_version=payload.model_version,
        dataset_version=payload.dataset_version,
        status="INICIADO",
        origin="MODELO_ML",
        trace_id=trace_id,
        actor=user.username,
        input_data=input_data,
        history=[],
    )
    db.add(run)
    db.commit()
    try:
        final_state = promotion_graph.invoke(
            state, config={"configurable": {"thread_id": run_id}}
        )
        _persist_state(run, final_state, db)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500, detail="No se pudo persistir la corrida de promoción"
        )
    return _serialize(run)


@router.get("/runs")
def list_promotions(
    db: Session = Depends(get_db),
    user: Usuario = Depends(require_scope("inventory:read")),
) -> list[dict[str, Any]]:
    runs = db.scalars(
        select(PromotionRun).order_by(
            PromotionRun.created_at.desc(), PromotionRun.id.desc()
        )
    )
    return [_serialize(run) for run in runs if _can_access_run(run, user)]


@router.get("/runs/{run_id}")
def get_promotion(
    run_id: str,
    db: Session = Depends(get_db),
    user: Usuario = Depends(require_scope("inventory:read")),
) -> dict[str, Any]:
    return _serialize(_get_scoped_run(run_id, db, user))


def _approve_run(
    run_id: str,
    payload: HumanDecision,
    db: Session,
    user: Usuario,
    idempotency_key: str | None,
) -> dict[str, Any]:
    _validate_actor(user)
    if payload.approved is None:
        raise HTTPException(
            status_code=422, detail="approved es obligatorio para aprobar"
        )
    run = _get_scoped_run(run_id, db, user)
    scope = authorized_center_ids(user)
    existing = _idempotent_run(
        db, idempotency_key, user, scope, _fingerprint(payload), "approve"
    )
    if existing is not None:
        return _serialize(existing)
    if run.status != "PENDIENTE_REVISION":
        raise HTTPException(
            status_code=409, detail="La corrida no está pendiente de revisión humana"
        )
    run.status = "APROBADO" if payload.approved else "RECHAZADO"
    run.reason = payload.reason
    _append_event(run, "human_review", run.status, payload.reason, user.username)
    if run.result:
        run.result = {
            **run.result,
            "human_review": {
                "approved": payload.approved,
                "reason": payload.reason,
                "actor": user.username,
            },
        }
    if idempotency_key:
        run.input_data = {
            **(run.input_data or {}),
            "_security": {
                "idempotency_key": idempotency_key,
                "fingerprint": _fingerprint(payload),
                "user_id": user.id,
                "scope": sorted(scope),
                "operation": "approve",
            },
        }
    db.commit()
    db.refresh(run)
    return _serialize(run)


@router.post("/runs/{run_id}/approve")
def approve(
    run_id: str,
    payload: HumanDecision,
    db: Session = Depends(get_db),
    user: Usuario = Depends(require_scope("models:promote")),
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
) -> dict[str, Any]:
    return _approve_run(run_id, payload, db, user, idempotency_key)


@router.post("/runs/{run_id}/promote")
def promote(
    run_id: str,
    payload: HumanDecision,
    request: Request,
    db: Session = Depends(get_db),
    user: Usuario = Depends(require_scope("models:promote")),
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
) -> dict[str, Any]:
    # Preserve the historical decision payload while allowing the new publish shape.
    if payload.approved is None:
        return _publish_run(
            run_id, PromotionPublish(reason=payload.reason), db, user, idempotency_key
        )
    return _approve_run(run_id, payload, db, user, idempotency_key)


def _publish_run(
    run_id: str,
    payload: PromotionPublish,
    db: Session,
    user: Usuario,
    idempotency_key: str | None,
) -> dict[str, Any]:
    _validate_actor(user)
    run = _get_scoped_run(run_id, db, user)
    scope = authorized_center_ids(user)
    fingerprint = _fingerprint(payload)
    existing = _idempotent_run(db, idempotency_key, user, scope, fingerprint, "publish")
    if existing is not None:
        return _serialize(existing)
    if run.status != "APROBADO":
        raise HTTPException(
            status_code=409, detail="Solo se puede promover una corrida aprobada"
        )
    run.status = "PROMOVIDO"
    run.reason = payload.reason
    _append_event(run, "promotion", "PROMOVIDO", payload.reason, user.username)
    if idempotency_key:
        run.input_data = {
            **(run.input_data or {}),
            "_security": {
                "idempotency_key": idempotency_key,
                "fingerprint": fingerprint,
                "user_id": user.id,
                "scope": sorted(scope),
                "operation": "publish",
            },
        }
    db.commit()
    db.refresh(run)
    return _serialize(run)


@router.post("/runs/{run_id}/publish")
def publish(
    run_id: str,
    payload: PromotionPublish,
    db: Session = Depends(get_db),
    user: Usuario = Depends(require_scope("models:promote")),
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
) -> dict[str, Any]:
    return _publish_run(run_id, payload, db, user, idempotency_key)


@router.post("/runs/{run_id}/rollback")
def rollback(
    run_id: str,
    payload: RollbackRequest,
    db: Session = Depends(get_db),
    user: Usuario = Depends(require_scope("models:promote")),
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
) -> dict[str, Any]:
    _validate_actor(user)
    run = _get_scoped_run(run_id, db, user)
    scope = authorized_center_ids(user)
    existing = _idempotent_run(
        db, idempotency_key, user, scope, _fingerprint(payload), "rollback"
    )
    if existing is not None:
        return _serialize(existing)
    if run.status not in {"APROBADO", "PROMOVIDO"}:
        raise HTTPException(
            status_code=409,
            detail="Solo se puede hacer rollback de una promoción aprobada",
        )
    run.status = "ROLLBACK"
    run.reason = payload.reason
    _append_event(run, "rollback", "ROLLBACK", payload.reason, user.username)
    if idempotency_key:
        run.input_data = {
            **(run.input_data or {}),
            "_security": {
                "idempotency_key": idempotency_key,
                "fingerprint": _fingerprint(payload),
                "user_id": user.id,
                "scope": sorted(scope),
                "operation": "rollback",
            },
        }
    db.commit()
    db.refresh(run)
    return _serialize(run)
