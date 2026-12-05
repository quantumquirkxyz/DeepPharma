from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Security
from sqlalchemy import and_, select
from sqlalchemy.orm import Session

from .auth import authorized_center_ids, get_current_user
from .database import get_db
from .models import (
    AlertaDesabastecimiento,
    InventarioActual,
    PrediccionRiesgo,
    PromotionRun,
    RevisionAlerta,
    Usuario,
)
from .notifications import SimulatedNotificationAdapter
from .schemas import (
    AlertDashboardRead,
    AlertManagementRead,
    AlertRead,
    AlertUpdate,
    PredictionRead,
    RiskRunCreate,
    RiskRunRead,
)

router = APIRouter(prefix="/api/v1", tags=["risk"])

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
    """ADR-057 coverage; None is INDETERMINADO, never zero risk."""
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


def _scoped_inventory(db: Session, user: Usuario):
    centers = authorized_center_ids(user)
    if not centers:
        return select(InventarioActual).where(False)
    return select(InventarioActual).where(InventarioActual.centro_salud_id.in_(centers))


def evaluate_inventory(
    db: Session,
    inventory: InventarioActual,
    trace_id: str,
    unidades_consumidas: int | None = None,
    dias_validos: int | None = None,
    ventana_dias: int = 30,
    critical_threshold: int = 10,
    medium_threshold: int = 30,
    risk_origin: str = "FALLBACK_DETERMINISTA",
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
        inventario_id=inventory.id,
        probabilidad=probability,
        nivel=level,
        horizonte_dias=ventana_dias,
        modelo_version="baseline-rules-1",
        dias_cobertura=coverage,
        origen=risk_origin,
        trace_id=trace_id,
    )
    db.add(prediction)
    db.flush()
    alert = None
    if level in {"CRITICA", "MEDIA"}:
        active_alert = db.scalars(
            select(AlertaDesabastecimiento).where(
                AlertaDesabastecimiento.inventario_id == inventory.id,
                AlertaDesabastecimiento.estado.not_in(["RESUELTA", "DESCARTADA"]),
            )
        ).first()
        if active_alert is None:
            alert = AlertaDesabastecimiento(
                inventario_id=inventory.id,
                prediccion_id=prediction.id,
                nivel=level,
                estado="NUEVA",
            )
            db.add(alert)
    return prediction, alert


@router.post("/risk/evaluate", response_model=list[PredictionRead])
def evaluate_risk(
    db: Session = Depends(get_db),
    user: Usuario = Security(get_current_user, scopes=["inventory:read"]),
    trace_id: str | None = Header(default=None, alias="X-Trace-Id"),
    correlation_id: str | None = Header(default=None, alias="X-Correlation-Id"),
    unidades_consumidas: int | None = Query(default=None, ge=0),
    dias_validos: int | None = Query(default=None, gt=0, le=365),
    ventana_dias: int = Query(default=30, gt=0, le=365),
    critical_threshold: int = Query(default=10, ge=0),
    medium_threshold: int = Query(default=30, ge=0),
) -> list[PrediccionRiesgo]:
    trace_id = trace_id or str(uuid4())
    if medium_threshold < critical_threshold:
        raise HTTPException(status_code=422, detail="Umbrales de riesgo inconsistentes")
    inventories = db.scalars(
        _scoped_inventory(db, user).order_by(InventarioActual.id)
    ).all()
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
        )
        for inventory in inventories
    ]
    db.commit()
    for _, alert in results:
        if alert is not None and alert.nivel == "CRITICA":
            db.refresh(alert)
            SimulatedNotificationAdapter(db).publish_critical(
                alert_id=alert.id,
                trace_id=trace_id,
                correlation_id=correlation_id,
            )
    return [prediction for prediction, _ in results]


def _run_payload(run: PromotionRun) -> dict[str, Any]:
    result = run.result or {}
    return {
        "run_id": run.id,
        "trace_id": run.trace_id,
        "origin": run.origin,
        "run_state": run.status,
        "created_at": run.created_at,
        "updated_at": run.updated_at,
        "fecha_corte": result.get("fecha_corte"),
        "horizonte_dias": result.get("horizonte_dias", 30),
        "modelo_version": run.model_version,
        "procesados": result.get("procesados", 0),
        "indeterminados": result.get("indeterminados", 0),
        "limitaciones": result.get("limitaciones", []),
        "resultados": result.get("resultados", []),
        "history": run.history or [],
    }


@router.post("/risk/runs", response_model=RiskRunRead, status_code=201)
def start_risk_run(
    payload: RiskRunCreate,
    db: Session = Depends(get_db),
    user: Usuario = Security(get_current_user, scopes=["inventory:read"]),
    trace_id: str | None = Header(default=None, alias="X-Trace-Id"),
) -> dict[str, Any]:
    trace_id = trace_id or str(uuid4())
    if (
        payload.centro_salud_id is not None
        and payload.centro_salud_id not in authorized_center_ids(user)
    ):
        raise HTTPException(
            status_code=403, detail="Centro de salud fuera del ámbito autorizado"
        )
    run_id = str(uuid4())
    run = PromotionRun(
        id=run_id,
        model_version=payload.modelo_version,
        dataset_version="inventory",
        status="PENDIENTE",
        origin=payload.origin,
        trace_id=trace_id,
        actor=user.username,
        reason=payload.motivo,
        input_data=payload.model_dump(mode="json"),
        history=[
            {
                "state": "PENDIENTE",
                "at": datetime.now(UTC).isoformat(),
                "actor": user.username,
            }
        ],
    )
    db.add(run)
    db.commit()
    db.refresh(run)
    run.status = "EJECUTANDO"
    run.history = [
        *run.history,
        {
            "state": "EJECUTANDO",
            "at": datetime.now(UTC).isoformat(),
            "actor": user.username,
        },
    ]
    db.commit()

    limitations: list[str] = []
    query = _scoped_inventory(db, user)
    if payload.centro_salud_id is not None:
        query = query.where(InventarioActual.centro_salud_id == payload.centro_salud_id)
    if payload.medicamento_id is not None:
        query = query.where(InventarioActual.medicamento_id == payload.medicamento_id)
    inventories = db.scalars(query.order_by(InventarioActual.id)).all()
    result_rows: list[dict[str, Any]] = []
    try:
        if not inventories:
            run.status = "FALLIDO"
            limitations.append("sin_entidades_elegibles")
        elif not payload.model_available and not (
            payload.fallback_enabled and payload.fallback_approved
        ):
            run.status = "FALLIDO"
            limitations.append("modelo_no_disponible_y_fallback_no_autorizado")
            for inventory in inventories:
                previous = db.scalars(
                    select(PrediccionRiesgo)
                    .where(PrediccionRiesgo.inventario_id == inventory.id)
                    .order_by(PrediccionRiesgo.id.desc())
                ).first()
                if previous is not None:
                    result_rows.append(
                        {
                            "inventario_id": inventory.id,
                            "prediccion_id": previous.id,
                            "vigencia": "DESACTUALIZADO",
                            "inventory_state": "DESACTUALIZADO",
                            "risk_level": _canonical_level(previous.nivel),
                            "risk_origin": previous.origen,
                        }
                    )
        else:
            risk_origin = (
                "MODELO_ML" if payload.model_available else "FALLBACK_DETERMINISTA"
            )
            if risk_origin == "FALLBACK_DETERMINISTA":
                limitations.append("fallback_determinista_autorizado")
            for inventory in inventories:
                prediction, _ = evaluate_inventory(
                    db,
                    inventory,
                    trace_id,
                    payload.unidades_consumidas,
                    payload.dias_validos,
                    payload.ventana_dias,
                    risk_origin=risk_origin,
                )
                if prediction.nivel == "INDETERMINADO":
                    limitations.append(f"datos_insuficientes:{inventory.id}")
                result_rows.append(
                    {
                        "inventario_id": inventory.id,
                        "prediccion_id": prediction.id,
                        "risk_level": _canonical_level(prediction.nivel),
                        "risk_origin": risk_origin,
                        "risk_result_state": "INDETERMINADO"
                        if prediction.nivel == "INDETERMINADO"
                        else (
                            "CALCULADO"
                            if risk_origin == "MODELO_ML"
                            else "FALLBACK_DETERMINISTA"
                        ),
                        "inventory_state": "ACTUAL",
                        "vigencia": "VIGENTE",
                        "fecha_corte": prediction.generado_en.isoformat()
                        if prediction.generado_en
                        else None,
                        "probabilidad": prediction.probabilidad,
                        "dias_cobertura": prediction.dias_cobertura,
                        "limitaciones": ["datos_insuficientes"]
                        if prediction.nivel == "INDETERMINADO"
                        else [],
                    }
                )
            run.status = "COMPLETADO"
        run.result = {
            "fecha_corte": (payload.fecha_corte or datetime.now(UTC)).isoformat(),
            "horizonte_dias": payload.horizonte_dias,
            "procesados": len(result_rows),
            "indeterminados": sum(
                row.get("risk_result_state") == "INDETERMINADO" for row in result_rows
            ),
            "limitaciones": sorted(set(limitations)),
            "resultados": result_rows,
        }
        run.history = [
            *run.history,
            {
                "state": run.status,
                "at": datetime.now(UTC).isoformat(),
                "actor": user.username,
                "limitaciones": sorted(set(limitations)),
            },
        ]
        db.commit()
        db.refresh(run)
    except Exception:
        db.rollback()
        run = db.get(PromotionRun, run_id)
        run.status = "FALLIDO"
        run.reason = "error_de_persistencia"
        run.result = {
            "fecha_corte": datetime.now(UTC).isoformat(),
            "horizonte_dias": payload.horizonte_dias,
            "procesados": 0,
            "indeterminados": 0,
            "limitaciones": ["error_de_persistencia"],
            "resultados": [],
        }
        db.commit()
        db.refresh(run)
    return _run_payload(run)


@router.get("/risk/runs/{run_id}", response_model=RiskRunRead)
def get_risk_run(
    run_id: str,
    db: Session = Depends(get_db),
    user: Usuario = Security(get_current_user, scopes=["inventory:read"]),
) -> dict[str, Any]:
    run = db.get(PromotionRun, run_id)
    if (
        run is None
        or run.origin not in {"MANUAL", "PROGRAMADA"}
        or run.actor != user.username
    ):
        raise HTTPException(status_code=404, detail="Corrida de riesgo no encontrada")
    return _run_payload(run)


@router.get("/risk/runs", response_model=list[RiskRunRead])
def list_risk_runs(
    db: Session = Depends(get_db),
    user: Usuario = Security(get_current_user, scopes=["inventory:read"]),
) -> list[dict[str, Any]]:
    runs = db.scalars(
        select(PromotionRun)
        .where(
            PromotionRun.origin.in_(["MANUAL", "PROGRAMADA"]),
            PromotionRun.actor == user.username,
        )
        .order_by(PromotionRun.created_at.desc())
    ).all()
    return [_run_payload(run) for run in runs]


@router.get("/predictions", response_model=list[PredictionRead])
def list_predictions(
    db: Session = Depends(get_db),
    user: Usuario = Security(get_current_user, scopes=["inventory:read"]),
) -> list[PrediccionRiesgo]:
    centers = authorized_center_ids(user)
    if not centers:
        return []
    return list(
        db.scalars(
            select(PrediccionRiesgo)
            .join(InventarioActual)
            .where(InventarioActual.centro_salud_id.in_(centers))
            .order_by(PrediccionRiesgo.id)
        )
    )


def _canonical_level(level: str) -> str:
    return {"CRITICA": "CRITICO", "MEDIA": "MEDIO", "BAJA": "OK"}.get(level, level)


def _alert_payload(alert: AlertaDesabastecimiento) -> dict[str, Any]:
    prediction = alert.prediccion
    inventory = alert.inventario
    level = _canonical_level(alert.nivel)
    origin = prediction.origen or "FALLBACK_DETERMINISTA"
    result_state = (
        "INDETERMINADO"
        if level == "INDETERMINADO"
        else (
            "FALLBACK_DETERMINISTA"
            if origin == "FALLBACK_DETERMINISTA"
            else "CALCULADO"
        )
    )
    return {
        "id": alert.id,
        "inventario_id": alert.inventario_id,
        "prediccion_id": alert.prediccion_id,
        "nivel": alert.nivel,
        "estado": alert.estado,
        "creada_en": alert.creada_en,
        "medicamento_id": inventory.medicamento_id,
        "medicamento": inventory.medicamento.nombre if inventory.medicamento else None,
        "centro_salud_id": inventory.centro_salud_id,
        "centro_salud": inventory.centro_salud.nombre
        if inventory.centro_salud
        else None,
        "risk_level": level,
        "risk_origin": origin,
        "risk_result_state": result_state,
        "inventory_state": "ACTUAL",
        "vigencia": "VIGENTE",
        "fecha_corte": prediction.generado_en,
        "probabilidad": prediction.probabilidad,
        "dias_cobertura": prediction.dias_cobertura,
        "horizonte_dias": prediction.horizonte_dias,
        "modelo_version": prediction.modelo_version,
        "limitaciones": (
            ["datos_insuficientes"] if result_state == "INDETERMINADO" else []
        ),
        "explicacion": None,
        "accion_sugerida": "Revisar disponibilidad y validar el contexto; no es una orden de compra.",
    }


def _alert_query(
    db: Session,
    user: Usuario,
    centro_salud_id: int | None = None,
    medicamento_id: int | None = None,
    nivel: str | None = None,
    estado: str | None = None,
    fecha_desde: datetime | None = None,
    fecha_hasta: datetime | None = None,
) -> list[AlertaDesabastecimiento]:
    centers = authorized_center_ids(user)
    if not centers:
        return []
    conditions = [
        InventarioActual.centro_salud_id.in_(centers),
        AlertaDesabastecimiento.estado != "RESUELTA",
    ]
    if centro_salud_id is not None:
        conditions.append(InventarioActual.centro_salud_id == centro_salud_id)
    if medicamento_id is not None:
        conditions.append(InventarioActual.medicamento_id == medicamento_id)
    if nivel is not None:
        levels = {nivel.upper()}
        if nivel.upper() == "CRITICO":
            levels.add("CRITICA")
        if nivel.upper() == "MEDIO":
            levels.add("MEDIA")
        if nivel.upper() == "OK":
            levels.add("BAJA")
        conditions.append(AlertaDesabastecimiento.nivel.in_(levels))
    if estado is not None:
        conditions.append(AlertaDesabastecimiento.estado == estado.upper())
    if fecha_desde is not None:
        conditions.append(AlertaDesabastecimiento.creada_en >= fecha_desde)
    if fecha_hasta is not None:
        conditions.append(AlertaDesabastecimiento.creada_en <= fecha_hasta)
    return list(
        db.scalars(
            select(AlertaDesabastecimiento)
            .join(InventarioActual)
            .where(and_(*conditions))
        ).all()
    )


def _priority(alert: AlertaDesabastecimiento) -> tuple[int, int]:
    return (
        {"CRITICA": 0, "CRITICO": 0, "MEDIA": 1, "MEDIO": 1, "BAJA": 2, "OK": 2}.get(
            alert.nivel, 3
        ),
        alert.id,
    )


@router.get("/alerts", response_model=list[AlertRead])
def list_alerts(
    db: Session = Depends(get_db),
    user: Usuario = Security(get_current_user, scopes=["inventory:read"]),
    centro_salud_id: int | None = Query(default=None, gt=0),
    medicamento_id: int | None = Query(default=None, gt=0),
    nivel: str | None = Query(default=None),
    estado: str | None = Query(default=None),
    fecha_desde: datetime | None = Query(default=None),
    fecha_hasta: datetime | None = Query(default=None),
) -> list[dict[str, Any]]:
    alerts = sorted(
        _alert_query(
            db,
            user,
            centro_salud_id,
            medicamento_id,
            nivel,
            estado,
            fecha_desde,
            fecha_hasta,
        ),
        key=_priority,
    )
    return [_alert_payload(alert) for alert in alerts]


@router.get("/alerts/dashboard", response_model=AlertDashboardRead)
def alert_dashboard(
    db: Session = Depends(get_db),
    user: Usuario = Security(get_current_user, scopes=["inventory:read"]),
    centro_salud_id: int | None = Query(default=None, gt=0),
    medicamento_id: int | None = Query(default=None, gt=0),
    nivel: str | None = Query(default=None),
    estado: str | None = Query(default=None),
    fecha_desde: datetime | None = Query(default=None),
    fecha_hasta: datetime | None = Query(default=None),
) -> dict[str, Any]:
    items = list_alerts(
        db,
        user,
        centro_salud_id,
        medicamento_id,
        nivel,
        estado,
        fecha_desde,
        fecha_hasta,
    )
    return {
        "estado": "DATOS" if items else "VACIO",
        "criterio_prioridad": "CRITICO>MEDIO>OK; INDETERMINADO separado",
        "items": items,
    }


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
        select(AlertaDesabastecimiento)
        .join(InventarioActual)
        .where(
            AlertaDesabastecimiento.id == alert_id,
            InventarioActual.centro_salud_id.in_(authorized_center_ids(user)),
        )
    )
    if alert is None:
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
    db: Session = Depends(get_db),
    user: Usuario = Security(get_current_user, scopes=["inventory:read"]),
) -> list[RevisionAlerta]:
    alert = db.scalar(
        select(AlertaDesabastecimiento)
        .join(InventarioActual)
        .where(
            AlertaDesabastecimiento.id == alert_id,
            InventarioActual.centro_salud_id.in_(authorized_center_ids(user)),
        )
    )
    if alert is None:
        raise HTTPException(status_code=404, detail="Alerta no encontrada")
    return list(
        db.scalars(
            select(RevisionAlerta)
            .where(RevisionAlerta.alerta_id == alert_id)
            .order_by(RevisionAlerta.id)
        )
    )


@router.get("/alerts/{alert_id}", response_model=AlertRead)
def alert_detail(
    alert_id: int,
    db: Session = Depends(get_db),
    user: Usuario = Security(get_current_user, scopes=["inventory:read"]),
) -> dict[str, Any]:
    alerts = _alert_query(db, user)
    alert = next((item for item in alerts if item.id == alert_id), None)
    if alert is None:
        raise HTTPException(status_code=404, detail="Alerta no encontrada")
    return _alert_payload(alert)
