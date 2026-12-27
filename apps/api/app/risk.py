import hashlib
import json
from contextlib import contextmanager
from dataclasses import dataclass
from functools import wraps
from threading import Lock
from uuid import uuid4

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Security
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .auth import authorized_center_ids, get_current_user
from .contracts import MAX_PAGE_SIZE, AdapterOutcome
from .database import get_db
from .domain.inventory.ports import InventoryReadModel, InventoryReadPort
from .infrastructure.inventory.repository import SqlAlchemyInventoryRepository
from .models import (
    AlertaDesabastecimiento,
    ApiIdempotency,
    PrediccionRiesgo,
    RevisionAlerta,
    Usuario,
)
from .notifications import SimulatedNotificationAdapter
from .schemas import AlertManagementRead, AlertRead, AlertUpdate, PredictionRead

router = APIRouter(prefix="/api/v1", tags=["risk"])


@dataclass
class _RiskLockEntry:
    lock: Lock
    users: int = 0


_risk_key_locks: dict[str, _RiskLockEntry] = {}
_risk_key_locks_guard = Lock()


@contextmanager
def _risk_evaluation_lock(key: str | None):
    lock_key = key or "__derived__"
    with _risk_key_locks_guard:
        entry = _risk_key_locks.setdefault(lock_key, _RiskLockEntry(Lock()))
        entry.users += 1
    entry.lock.acquire()
    try:
        yield
    finally:
        entry.lock.release()
        with _risk_key_locks_guard:
            entry.users -= 1
            if entry.users == 0 and _risk_key_locks.get(lock_key) is entry:
                del _risk_key_locks[lock_key]


def serialize_risk_evaluation(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        with _risk_evaluation_lock(kwargs.get("idempotency_key")):
            return fn(*args, **kwargs)

    return wrapped


TRANSITIONS = {
    "NUEVA": {"RECONOCIDA", "EN_REVISION", "DESCARTADA"},
    "RECONOCIDA": {"EN_REVISION", "DESCARTADA"},
    "EN_REVISION": {"RESUELTA", "DESCARTADA"},
}


def calculate_coverage(
    stock_disponible: int,
    unidades_consumidas: int | None,
    dias_validos: int | None,
    *,
    ventana_dias: int = 30,
) -> float | None:
    """Risk coverage; None is INDETERMINADO, never zero risk."""
    if (
        unidades_consumidas is None
        or dias_validos is None
        or unidades_consumidas <= 0
        or dias_validos <= 0
        or dias_validos > ventana_dias
    ):
        return None
    consumo_diario = unidades_consumidas / dias_validos
    return stock_disponible / consumo_diario


def classify_stock(
    stock: int,
    *,
    critical_threshold: int = 10,
    medium_threshold: int = 30,
) -> tuple[str, float]:
    if stock <= critical_threshold:
        return "CRITICA", 0.95
    if stock <= medium_threshold:
        return "MEDIA", 0.65
    return "BAJA", 0.15


def _inventory_port(db: Session) -> InventoryReadPort:
    return SqlAlchemyInventoryRepository(db)


def _scoped_inventory(
    db: Session, user: Usuario, inventory_port: InventoryReadPort | None = None
) -> list[InventoryReadModel]:
    port = inventory_port or _inventory_port(db)
    return port.scoped_inventory(db, authorized_center_ids(user))


def evaluate_inventory(
    db: Session,
    inventory: InventoryReadModel,
    trace_id: str,
    unidades_consumidas: int | None = None,
    dias_validos: int | None = None,
    ventana_dias: int = 30,
    critical_threshold: int = 10,
    medium_threshold: int = 30,
    idempotency_key: str | None = None,
    idempotency_fingerprint: str | None = None,
    idempotency_user_id: int | None = None,
) -> tuple[PrediccionRiesgo, AlertaDesabastecimiento | None]:
    coverage = calculate_coverage(
        inventory.stock_actual,
        unidades_consumidas,
        dias_validos,
        ventana_dias=ventana_dias,
    )
    if coverage is None:
        level, probability = "INDETERMINADO", 0.0
    else:
        level, probability = classify_stock(
            inventory.stock_actual,
            critical_threshold=critical_threshold,
            medium_threshold=medium_threshold,
        )
    prediction = PrediccionRiesgo(
        inventario_id=inventory.inventory_id,
        probabilidad=probability,
        nivel=level,
        horizonte_dias=ventana_dias,
        modelo_version="baseline-rules-1",
        dias_cobertura=coverage,
        limitaciones=(
            []
            if coverage is not None
            else ["Cobertura indeterminada: faltan unidades_consumidas o dias_validos"]
        ),
        origen="BASELINE_DETERMINISTA",
        trace_id=trace_id,
        idempotency_key=idempotency_key,
        idempotency_fingerprint=idempotency_fingerprint,
        idempotency_user_id=idempotency_user_id,
    )
    db.add(prediction)
    db.flush()
    alert = None
    if level == "CRITICA":
        active_alert = db.scalars(
            select(AlertaDesabastecimiento).where(
                AlertaDesabastecimiento.inventario_id == inventory.inventory_id,
                AlertaDesabastecimiento.estado.not_in(["RESUELTA", "DESCARTADA"]),
            )
        ).first()
        if active_alert is None:
            alert = AlertaDesabastecimiento(
                inventario_id=inventory.inventory_id,
                prediccion_id=prediction.id,
                nivel=level,
                estado="NUEVA",
            )
            db.add(alert)
        else:
            alert = active_alert
    return prediction, alert


@router.post("/risk/evaluate", response_model=list[PredictionRead])
@serialize_risk_evaluation
def evaluate_risk(
    db: Session = Depends(get_db),
    user: Usuario = Security(get_current_user, scopes=["inventory:read"]),
    limit: int = Query(default=MAX_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE),
    trace_id: str | None = Header(default=None, alias="X-Trace-Id"),
    correlation_id: str | None = Header(default=None, alias="X-Correlation-Id"),
    idempotency_key: str | None = Header(
        default=None, min_length=1, max_length=160, alias="Idempotency-Key"
    ),
    adapter_outcome: AdapterOutcome = Query(default=AdapterOutcome.REGISTERED),
    unidades_consumidas: int | None = Query(default=None, ge=0),
    dias_validos: int | None = Query(default=None, gt=0, le=365),
    ventana_dias: int = Query(default=30, gt=0, le=365),
    critical_threshold: int = Query(default=10, ge=0),
    medium_threshold: int = Query(default=30, ge=0),
) -> list[PrediccionRiesgo]:
    trace_id = trace_id or str(uuid4())
    request_fingerprint = hashlib.sha256(
        json.dumps(
            {
                "limit": limit,
                "unidades_consumidas": unidades_consumidas,
                "dias_validos": dias_validos,
                "ventana_dias": ventana_dias,
                "critical_threshold": critical_threshold,
                "medium_threshold": medium_threshold,
                "adapter_outcome": adapter_outcome.value,
            },
            sort_keys=True,
        ).encode()
    ).hexdigest()
    idempotency_key = idempotency_key or f"risk:{user.id}:{request_fingerprint}"
    existing_claim = db.scalar(
        select(ApiIdempotency).where(ApiIdempotency.key == idempotency_key)
    )
    if existing_claim is not None:
        if any(
            value != expected
            for value, expected in (
                (existing_claim.fingerprint, request_fingerprint),
                (existing_claim.user_id, user.id),
                (existing_claim.operation, "risk-evaluate"),
            )
        ):
            raise HTTPException(status_code=409, detail="Idempotency-Key ya usado")
        return list(
            db.scalars(
                select(PrediccionRiesgo)
                .where(PrediccionRiesgo.id.in_(existing_claim.resource_ids))
                .order_by(PrediccionRiesgo.id)
            )
        )
    if medium_threshold < critical_threshold:
        raise HTTPException(status_code=422, detail="Umbrales de riesgo inconsistentes")
    claim = ApiIdempotency(
        key=idempotency_key,
        fingerprint=request_fingerprint,
        user_id=user.id,
        operation="risk-evaluate",
        resource_ids=[],
    )
    try:
        # Keep a uniqueness failure inside a savepoint. This works with both
        # SQLite and PostgreSQL: a concurrent insert either waits for the
        # winner or leaves a committed claim to replay.
        with db.begin_nested():
            db.add(claim)
            db.flush()
    except IntegrityError as error:
        existing_claim = db.scalar(
            select(ApiIdempotency)
            .where(ApiIdempotency.key == idempotency_key)
            .with_for_update()
        )
        if existing_claim is None or existing_claim.fingerprint != request_fingerprint:
            raise HTTPException(
                status_code=409, detail="Idempotency-Key ya usado"
            ) from error
        return list(
            db.scalars(
                select(PrediccionRiesgo)
                .where(PrediccionRiesgo.id.in_(existing_claim.resource_ids))
                .order_by(PrediccionRiesgo.id)
            )
        )
    inventories = _scoped_inventory(db, user)[:limit]
    results = [
        evaluate_inventory(
            db,
            inventory,
            trace_id,
            unidades_consumidas,
            dias_validos,
            ventana_dias,
            critical_threshold,
            medium_threshold,
            idempotency_key,
            request_fingerprint,
            user.id,
        )
        for inventory in inventories
    ]
    db.flush()
    for prediction, alert in results:
        if alert is not None:
            db.refresh(alert)
            notification = SimulatedNotificationAdapter(db).publish_critical(
                alert_id=alert.id,
                trace_id=trace_id,
                correlation_id=correlation_id,
                outcome=adapter_outcome,
            )
            prediction.adapter_outcome = AdapterOutcome(notification.resultado)
    claim.resource_ids = [prediction.id for prediction, _ in results]
    db.commit()
    return [prediction for prediction, _ in results]


@router.get("/predictions", response_model=list[PredictionRead])
def list_predictions(
    limit: int = Query(default=MAX_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE),
    db: Session = Depends(get_db),
    user: Usuario = Security(get_current_user, scopes=["inventory:read"]),
) -> list[PrediccionRiesgo]:
    centers = authorized_center_ids(user)
    if not centers:
        return []
    inventory_ids = {
        item.inventory_id
        for item in _inventory_port(db).inventory_join_keys(db, centers)
    }
    if not inventory_ids:
        return []
    return list(
        db.scalars(
            select(PrediccionRiesgo)
            .where(PrediccionRiesgo.inventario_id.in_(inventory_ids))
            .order_by(PrediccionRiesgo.id)
            .limit(limit)
        )
    )


@router.get("/alerts", response_model=list[AlertRead])
def list_alerts(
    limit: int = Query(default=MAX_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE),
    db: Session = Depends(get_db),
    user: Usuario = Security(get_current_user, scopes=["inventory:read"]),
) -> list[AlertaDesabastecimiento]:
    centers = authorized_center_ids(user)
    if not centers:
        return []
    inventory_ids = {
        item.inventory_id
        for item in _inventory_port(db).inventory_join_keys(db, centers)
    }
    if not inventory_ids:
        return []
    return list(
        db.scalars(
            select(AlertaDesabastecimiento)
            .where(
                AlertaDesabastecimiento.inventario_id.in_(inventory_ids),
                AlertaDesabastecimiento.estado != "RESUELTA",
            )
            .order_by(AlertaDesabastecimiento.id)
            .limit(limit)
        )
    )


@router.patch("/alerts/{alert_id}", response_model=AlertRead)
def update_alert(
    alert_id: int,
    payload: AlertUpdate,
    db: Session = Depends(get_db),
    user: Usuario = Security(get_current_user, scopes=["alerts:manage"]),
    trace_id: str | None = Header(default=None, alias="X-Trace-Id"),
) -> AlertaDesabastecimiento:
    trace_id = trace_id or str(uuid4())
    alert = db.scalar(
        select(AlertaDesabastecimiento).where(AlertaDesabastecimiento.id == alert_id)
    )
    authorized_inventory_ids = {
        item.inventory_id for item in _scoped_inventory(db, user)
    }
    if alert is None or alert.inventario_id not in authorized_inventory_ids:
        raise HTTPException(status_code=404, detail="Alerta no encontrada")
    if alert.estado in {"RESUELTA", "DESCARTADA"}:
        raise HTTPException(status_code=409, detail="La alerta ya está cerrada")
    if payload.estado not in TRANSITIONS.get(alert.estado, set()):
        raise HTTPException(status_code=409, detail="Transición de alerta no permitida")
    if not payload.observacion or not payload.observacion.strip():
        raise HTTPException(status_code=422, detail="La observación es obligatoria")

    previous_state = alert.estado
    revision = RevisionAlerta(
        alerta_id=alert.id,
        estado_anterior=previous_state,
        estado_nuevo=payload.estado,
        actor=user.username,
        observacion=payload.observacion,
        trace_id=trace_id,
        correlation_id=payload.correlation_id,
    )
    alert.estado = payload.estado
    db.add(revision)
    db.commit()
    db.refresh(alert)
    return alert


@router.get("/alerts/{alert_id}/history", response_model=list[AlertManagementRead])
@router.get("/alerts/{alert_id}/revisions", response_model=list[AlertManagementRead])
def alert_history(
    alert_id: int,
    limit: int = Query(default=MAX_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE),
    db: Session = Depends(get_db),
    user: Usuario = Security(get_current_user, scopes=["inventory:read"]),
) -> list[RevisionAlerta]:
    alert = db.scalar(
        select(AlertaDesabastecimiento).where(AlertaDesabastecimiento.id == alert_id)
    )
    authorized_inventory_ids = {
        item.inventory_id for item in _scoped_inventory(db, user)
    }
    if alert is None or alert.inventario_id not in authorized_inventory_ids:
        raise HTTPException(status_code=404, detail="Alerta no encontrada")
    return list(
        db.scalars(
            select(RevisionAlerta)
            .where(RevisionAlerta.alerta_id == alert_id)
            .order_by(RevisionAlerta.id)
            .limit(limit)
        )
    )
