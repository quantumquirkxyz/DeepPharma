import hashlib
import json
from dataclasses import dataclass
from datetime import UTC, date, datetime
from uuid import uuid4

from fastapi import HTTPException, Security
from sqlalchemy import case, func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ...application.auth.dependencies import authorized_center_ids, get_current_user
from ...domain.inventory.entities import inventory_state
from ...infrastructure.inventory.repository import SqlAlchemyInventoryRepository
from ...models import (
    ApiIdempotency,
    AuditoriaLecturaInventario,
    CentroSalud,
    InventarioActual,
    Medicamento,
    RegistroInventario,
    Usuario,
)
from ...schemas import InventoryCreate


@dataclass(frozen=True)
class InventoryReadContext:
    user: Usuario
    centers: set[int]


def inventory_read_context(
    user: Usuario = Security(get_current_user, scopes=["inventory:read"]),
) -> InventoryReadContext:
    return InventoryReadContext(user=user, centers=authorized_center_ids(user))


def _record_inventory_read(
    db: Session,
    user: Usuario,
    centers: set[int],
    action: str,
    outcome: str,
    trace_id: str,
    inventory_id: int | None = None,
) -> None:
    db.add(
        AuditoriaLecturaInventario(
            actor=user.username,
            centros_autorizados=sorted(centers),
            accion=action,
            resultado=outcome,
            inventario_id=inventory_id,
            trace_id=trace_id,
        )
    )


def _inventory_read_payload(
    inventory: InventarioActual, db: Session
) -> dict[str, object]:
    history = SqlAlchemyInventoryRepository(db).latest_history(inventory.id)
    provenance = (
        {
            "fuente": history.fuente,
            "actor": history.actor,
            "registrado_en": history.registrado_en,
            "trace_id": history.trace_id,
            "previous_hash": history.previous_hash,
            "integrity_hash": history.integrity_hash,
        }
        if history is not None
        else None
    )
    return {
        "id": inventory.id,
        "medicamento_id": inventory.medicamento_id,
        "centro_salud_id": inventory.centro_salud_id,
        "stock_actual": inventory.stock_actual,
        "version": inventory.version,
        "periodo": inventory.periodo,
        "actualizado_en": inventory.actualizado_en,
        "estado": inventory_state(inventory.periodo),
        "provenance": provenance,
    }


def list_inventory(
    limit: int,
    medicamento_id: int | None,
    centro_salud_id: int | None,
    periodo: str | None,
    fecha: date | None,
    estado: str | None,
    db: Session,
    context: InventoryReadContext,
    trace_id: str | None,
) -> list[dict[str, object]]:
    trace_id = trace_id or str(uuid4())
    user = context.user
    centers = context.centers
    if estado is not None and estado not in {"ACTUAL", "DESACTUALIZADO"}:
        raise HTTPException(
            status_code=422,
            detail="estado debe ser ACTUAL o DESACTUALIZADO",
        )
    if not centers:
        _record_inventory_read(
            db, user, centers, "LISTAR_INVENTARIO", "DENEGADO_SIN_AMBITO", trace_id
        )
        db.commit()
        raise HTTPException(status_code=403, detail="Ámbito autorizado requerido")
    if centro_salud_id is not None and centro_salud_id not in centers:
        _record_inventory_read(
            db,
            user,
            centers,
            "LISTAR_INVENTARIO",
            "DENEGADO_FUERA_DE_AMBITO",
            trace_id,
        )
        db.commit()
        raise HTTPException(
            status_code=403, detail="Centro fuera del ámbito autorizado"
        )

    query = (
        select(InventarioActual)
        .where(InventarioActual.centro_salud_id.in_(centers))
        .order_by(InventarioActual.id)
    )
    if medicamento_id is not None:
        query = query.where(InventarioActual.medicamento_id == medicamento_id)
    if centro_salud_id is not None:
        query = query.where(InventarioActual.centro_salud_id == centro_salud_id)
    if periodo is not None:
        query = query.where(InventarioActual.periodo == periodo)
    if fecha is not None:
        query = query.where(
            func.date(InventarioActual.actualizado_en) == fecha.isoformat()
        )
    if estado is not None:
        current_period = datetime.now(UTC).strftime("%Y-%m")
        state_expression = case(
            (InventarioActual.periodo.is_(None), "ACTUAL"),
            (InventarioActual.periodo == current_period, "ACTUAL"),
            else_="DESACTUALIZADO",
        )
        query = query.where(state_expression == estado)
    records = list(db.scalars(query.limit(limit)))
    for record in records:
        _record_inventory_read(
            db, user, centers, "LISTAR_INVENTARIO", "LEIDO", trace_id, record.id
        )
    if not records:
        _record_inventory_read(
            db, user, centers, "LISTAR_INVENTARIO", "VACIO", trace_id
        )
    db.commit()
    return [_inventory_read_payload(record, db) for record in records]


def inventory_detail(
    inventory_id: int,
    db: Session,
    context: InventoryReadContext,
    trace_id: str | None,
) -> dict[str, object]:
    trace_id = trace_id or str(uuid4())
    user = context.user
    centers = context.centers
    if not centers:
        _record_inventory_read(
            db, user, centers, "DETALLE_INVENTARIO", "DENEGADO_SIN_AMBITO", trace_id
        )
        db.commit()
        raise HTTPException(status_code=403, detail="Ámbito autorizado requerido")

    inventory = SqlAlchemyInventoryRepository(db).current(inventory_id)
    if inventory is None:
        _record_inventory_read(
            db,
            user,
            centers,
            "DETALLE_INVENTARIO",
            "NO_ENCONTRADO",
            trace_id,
            inventory_id,
        )
        db.commit()
        raise HTTPException(status_code=404, detail="Inventario no encontrado")
    if inventory.centro_salud_id not in centers:
        _record_inventory_read(
            db,
            user,
            centers,
            "DETALLE_INVENTARIO",
            "DENEGADO_FUERA_DE_AMBITO",
            trace_id,
        )
        db.commit()
        raise HTTPException(
            status_code=403, detail="Centro fuera del ámbito autorizado"
        )

    _record_inventory_read(
        db, user, centers, "DETALLE_INVENTARIO", "LEIDO", trace_id, inventory_id
    )
    db.commit()
    return _inventory_read_payload(inventory, db)


def create_inventory(
    payload: InventoryCreate,
    db: Session,
    user: Usuario,
    trace_id: str | None,
    idempotency_key: str | None,
) -> InventarioActual:
    trace_id = trace_id or str(uuid4())
    fingerprint = hashlib.sha256(
        json.dumps(payload.model_dump(mode="json"), sort_keys=True).encode()
    ).hexdigest()
    idempotency_key = idempotency_key or f"inventory:{user.id}:{fingerprint}"
    existing = db.scalar(
        select(ApiIdempotency).where(ApiIdempotency.key == idempotency_key)
    )
    if existing is not None:
        if (
            existing.fingerprint != fingerprint
            or existing.user_id != user.id
            or existing.operation != "inventory"
        ):
            raise HTTPException(status_code=409, detail="Idempotency-Key ya usado")
        existing_inventory = db.get(InventarioActual, existing.resource_ids[0])
        if existing_inventory is None:
            raise HTTPException(
                status_code=409, detail="Inventario idempotente no encontrado"
            )
        return existing_inventory
    if db.get(Medicamento, payload.medicamento_id) is None:
        raise HTTPException(status_code=404, detail="Medicamento no encontrado")
    if db.get(CentroSalud, payload.centro_salud_id) is None:
        raise HTTPException(status_code=404, detail="Centro de salud no encontrado")
    if payload.centro_salud_id not in authorized_center_ids(user):
        raise HTTPException(
            status_code=403, detail="Centro fuera del ámbito autorizado"
        )

    inventory = (
        db.query(InventarioActual)
        .filter_by(
            medicamento_id=payload.medicamento_id,
            centro_salud_id=payload.centro_salud_id,
        )
        .one_or_none()
    )
    previous_stock = inventory.stock_actual if inventory else 0
    try:
        if inventory is None:
            inventory = InventarioActual(
                medicamento_id=payload.medicamento_id,
                centro_salud_id=payload.centro_salud_id,
                stock_actual=payload.stock_actual,
                periodo=payload.periodo,
            )
            db.add(inventory)
            db.flush()
        else:
            if payload.expected_version is None:
                db.rollback()
                raise HTTPException(
                    status_code=422,
                    detail="expected_version es obligatorio para actualizar inventario",
                )
            expected_version = payload.expected_version
            update_values: dict[str, object] = {
                "stock_actual": payload.stock_actual,
                "version": InventarioActual.version + 1,
                "actualizado_en": func.now(),
            }
            if payload.periodo is not None:
                update_values["periodo"] = payload.periodo
            result = db.execute(
                update(InventarioActual)
                .where(
                    InventarioActual.id == inventory.id,
                    InventarioActual.version == expected_version,
                )
                .values(**update_values)
            )
            if getattr(result, "rowcount", 0) != 1:
                db.rollback()
                raise HTTPException(
                    status_code=409, detail="Conflicto de versión de inventario"
                )
            db.refresh(inventory)

        db.add(
            RegistroInventario(
                inventario_id=inventory.id,
                stock_anterior=previous_stock,
                stock_nuevo=payload.stock_actual,
                fuente="MANUAL",
                actor=user.username,
                trace_id=trace_id,
                periodo=inventory.periodo,
                version=inventory.version,
                estado=inventory_state(inventory.periodo),
                actualizado_en=inventory.actualizado_en or datetime.now(UTC),
            )
        )
        db.add(
            ApiIdempotency(
                key=idempotency_key,
                fingerprint=fingerprint,
                user_id=user.id,
                operation="inventory",
                resource_ids=[inventory.id],
            )
        )
        db.commit()
    except IntegrityError as error:
        db.rollback()
        existing = db.scalar(
            select(ApiIdempotency).where(ApiIdempotency.key == idempotency_key)
        )
        if existing is not None and existing.fingerprint == fingerprint:
            existing_inventory = db.get(InventarioActual, existing.resource_ids[0])
            if existing_inventory is not None:
                return existing_inventory
        raise HTTPException(
            status_code=409,
            detail="Conflicto de inventario; reintente con la versión actual",
        ) from error
    db.refresh(inventory)
    return inventory


def inventory_history(
    inventory_id: int,
    limit: int,
    db: Session,
    context: InventoryReadContext,
    trace_id: str | None,
) -> list[dict[str, object]]:
    trace_id = trace_id or str(uuid4())
    user = context.user
    centers = context.centers
    if not centers:
        _record_inventory_read(
            db, user, centers, "HISTORIAL_INVENTARIO", "DENEGADO_SIN_AMBITO", trace_id
        )
        db.commit()
        raise HTTPException(status_code=403, detail="Ámbito autorizado requerido")
    inventory = SqlAlchemyInventoryRepository(db).current(inventory_id)
    if inventory is None:
        _record_inventory_read(
            db,
            user,
            centers,
            "HISTORIAL_INVENTARIO",
            "NO_ENCONTRADO",
            trace_id,
            inventory_id,
        )
        db.commit()
        raise HTTPException(status_code=404, detail="Inventario no encontrado")
    if inventory.centro_salud_id not in centers:
        _record_inventory_read(
            db,
            user,
            centers,
            "HISTORIAL_INVENTARIO",
            "DENEGADO_FUERA_DE_AMBITO",
            trace_id,
        )
        db.commit()
        raise HTTPException(
            status_code=403, detail="Centro fuera del ámbito autorizado"
        )
    records = list(
        db.scalars(
            select(RegistroInventario)
            .where(RegistroInventario.inventario_id == inventory_id)
            .order_by(RegistroInventario.registrado_en)
            .limit(limit)
        )
    )
    _record_inventory_read(
        db,
        user,
        centers,
        "HISTORIAL_INVENTARIO",
        "LEIDO" if records else "VACIO",
        trace_id,
        inventory_id,
    )
    db.commit()
    return [
        {
            "id": record.id,
            "inventario_id": record.inventario_id,
            "stock_anterior": record.stock_anterior,
            "stock_nuevo": record.stock_nuevo,
            "fuente": record.fuente,
            "actor": record.actor,
            "registrado_en": record.registrado_en,
            "trace_id": record.trace_id,
            "previous_hash": record.previous_hash,
            "integrity_hash": record.integrity_hash,
            "medicamento_id": inventory.medicamento_id,
            "centro_salud_id": inventory.centro_salud_id,
            "periodo": record.periodo,
            "version": record.version,
            "estado": record.estado,
            "actualizado_en": record.actualizado_en,
        }
        for record in records
    ]
