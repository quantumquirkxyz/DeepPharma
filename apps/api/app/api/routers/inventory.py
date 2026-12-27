from datetime import date

from fastapi import APIRouter, Depends, Header, Query, Security, status
from sqlalchemy.orm import Session

from ...application.auth.dependencies import get_current_user
from ...application.inventory.use_cases import (
    InventoryReadContext,
    create_inventory,
    inventory_detail,
    inventory_history,
    inventory_read_context,
    list_inventory,
)
from ...database import get_db
from ...models import Usuario
from ...schemas import InventoryCreate, InventoryHistoryRead, InventoryRead

router = APIRouter(prefix="/api/v1/inventory", tags=["inventory"])


@router.get("", response_model=list[InventoryRead])
def list_inventory_route(
    limit: int = Query(default=100, ge=1, le=100),
    medicamento_id: int | None = Query(default=None, gt=0),
    centro_salud_id: int | None = Query(default=None, gt=0),
    periodo: str | None = Query(default=None, min_length=1, max_length=80),
    fecha: date | None = Query(default=None),
    estado: str | None = Query(default=None),
    db: Session = Depends(get_db),
    context: InventoryReadContext = Depends(inventory_read_context),
    trace_id: str | None = Header(default=None, alias="X-Trace-Id"),
) -> list[dict[str, object]]:
    return list_inventory(
        limit,
        medicamento_id,
        centro_salud_id,
        periodo,
        fecha,
        estado,
        db,
        context,
        trace_id,
    )


@router.get("/{inventory_id}", response_model=InventoryRead)
def inventory_detail_route(
    inventory_id: int,
    db: Session = Depends(get_db),
    context: InventoryReadContext = Depends(inventory_read_context),
    trace_id: str | None = Header(default=None, alias="X-Trace-Id"),
) -> dict[str, object]:
    return inventory_detail(inventory_id, db, context, trace_id)


@router.post("", response_model=InventoryRead, status_code=status.HTTP_201_CREATED)
def create_inventory_route(
    payload: InventoryCreate,
    db: Session = Depends(get_db),
    user: Usuario = Security(get_current_user, scopes=["inventory:write"]),
    trace_id: str | None = Header(default=None, alias="X-Trace-Id"),
    idempotency_key: str | None = Header(
        default=None, min_length=1, max_length=160, alias="Idempotency-Key"
    ),
) -> object:
    return create_inventory(payload, db, user, trace_id, idempotency_key)


@router.get("/{inventory_id}/history", response_model=list[InventoryHistoryRead])
def inventory_history_route(
    inventory_id: int,
    limit: int = Query(default=100, ge=1, le=100),
    db: Session = Depends(get_db),
    context: InventoryReadContext = Depends(inventory_read_context),
    trace_id: str | None = Header(default=None, alias="X-Trace-Id"),
) -> list[dict[str, object]]:
    return inventory_history(inventory_id, limit, db, context, trace_id)
