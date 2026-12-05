"""Read-only projections and deterministic exports for public API consumers."""

from __future__ import annotations

from typing import Any
from uuid import uuid4

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Response, Security
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .auth import authorized_center_ids, get_current_user
from .database import get_db
from .models import AlertaDesabastecimiento, InventarioActual, PrediccionRiesgo, Usuario
from .reports_data import collection_csv
from .risk import _alert_payload
from .schemas import AlertPage, PageMeta, PredictionPage, PredictionRead, ReportRead

router = APIRouter(prefix="/api/v1", tags=["reports"])
MAX_LIMIT = 200


def _page(offset: int, limit: int, total: int) -> PageMeta:
    return PageMeta(
        offset=offset, limit=limit, total=total, estado="DATOS" if total else "VACIO"
    )


@router.get(
    "/predictions/query",
    response_model=PredictionPage,
    summary="Consultar predicciones paginadas",
)
def query_predictions(
    db: Session = Depends(get_db),
    user: Usuario = Security(get_current_user, scopes=["inventory:read"]),
    offset: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=MAX_LIMIT),
    centro_salud_id: int | None = Query(None, gt=0),
    medicamento_id: int | None = Query(None, gt=0),
    nivel: str | None = Query(None, min_length=1, max_length=30),
) -> PredictionPage:
    centers = authorized_center_ids(user)
    conditions: list[Any] = (
        [InventarioActual.centro_salud_id.in_(centers)] if centers else [False]
    )
    if centro_salud_id is not None:
        conditions.append(InventarioActual.centro_salud_id == centro_salud_id)
    if medicamento_id is not None:
        conditions.append(InventarioActual.medicamento_id == medicamento_id)
    if nivel is not None:
        conditions.append(PrediccionRiesgo.nivel == nivel.upper())
    base = select(PrediccionRiesgo).join(InventarioActual).where(*conditions)
    total = db.scalar(select(func.count()).select_from(base.subquery())) or 0
    rows = db.scalars(
        base.order_by(PrediccionRiesgo.id).offset(offset).limit(limit)
    ).all()
    return PredictionPage(
        meta=_page(offset, limit, total),
        items=[PredictionRead.model_validate(row) for row in rows],
    )


@router.get(
    "/alerts/query", response_model=AlertPage, summary="Consultar alertas paginadas"
)
def query_alerts(
    db: Session = Depends(get_db),
    user: Usuario = Security(get_current_user, scopes=["inventory:read"]),
    offset: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=MAX_LIMIT),
    centro_salud_id: int | None = Query(None, gt=0),
    medicamento_id: int | None = Query(None, gt=0),
    estado: str | None = Query(None, min_length=1, max_length=30),
    nivel: str | None = Query(None, min_length=1, max_length=30),
) -> AlertPage:
    centers = authorized_center_ids(user)
    conditions: list[Any] = (
        [InventarioActual.centro_salud_id.in_(centers)] if centers else [False]
    )
    if centro_salud_id is not None:
        conditions.append(InventarioActual.centro_salud_id == centro_salud_id)
    if medicamento_id is not None:
        conditions.append(InventarioActual.medicamento_id == medicamento_id)
    if estado is not None:
        conditions.append(AlertaDesabastecimiento.estado == estado.upper())
    if nivel is not None:
        levels = {nivel.upper()}
        levels.update({"CRITICA" if nivel.upper() == "CRITICO" else nivel.upper()})
        conditions.append(AlertaDesabastecimiento.nivel.in_(levels))
    base = select(AlertaDesabastecimiento).join(InventarioActual).where(*conditions)
    total = db.scalar(select(func.count()).select_from(base.subquery())) or 0
    rows = db.scalars(
        base.order_by(AlertaDesabastecimiento.id).offset(offset).limit(limit)
    ).all()
    return AlertPage(
        meta=_page(offset, limit, total), items=[_alert_payload(row) for row in rows]
    )


def _report(kind: str, items: list[dict[str, Any]], trace_id: str) -> dict[str, Any]:
    return {
        "operation": kind,
        "status": "DATOS" if items else "VACIO",
        "trace_id": trace_id,
        "data": {"count": len(items), "items": items},
        "errors": [],
    }


@router.get(
    "/reports/{kind}",
    response_model=ReportRead,
    summary="Obtener reporte de predicciones o alertas",
)
def get_report(
    kind: str,
    db: Session = Depends(get_db),
    user: Usuario = Security(get_current_user, scopes=["inventory:read"]),
    trace_id: str | None = Header(None, alias="X-Trace-Id"),
    offset: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=MAX_LIMIT),
) -> dict[str, Any]:
    trace = trace_id or str(uuid4())
    if kind == "predictions":
        page = query_predictions(db, user, offset, limit, None, None, None)
        items = [item.model_dump(mode="json", by_alias=True) for item in page.items]
    elif kind == "alerts":
        page = query_alerts(db, user, offset, limit, None, None, None, None)
        items = [item.model_dump(mode="json", by_alias=True) for item in page.items]
    else:
        raise HTTPException(status_code=404, detail="Reporte no encontrado")
    return _report(kind, items, trace)


@router.get("/reports/{kind}/export", summary="Exportar reporte en JSON o CSV")
def export_report(
    kind: str,
    db: Session = Depends(get_db),
    user: Usuario = Security(get_current_user, scopes=["inventory:read"]),
    format: str = Query("csv", pattern="^(csv|json)$"),
    offset: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=MAX_LIMIT),
    trace_id: str | None = Header(None, alias="X-Trace-Id"),
) -> Response:
    report = get_report(kind, db, user, trace_id, offset, limit)
    if format == "json":
        from fastapi.responses import JSONResponse

        return JSONResponse(report)
    items = report["data"]["items"]
    return Response(
        collection_csv(items),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{kind}.csv"'},
    )


__all__ = ["router"]
