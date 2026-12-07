from fastapi import APIRouter, Depends, Security
from sqlalchemy import select
from sqlalchemy.orm import Session

from .auth import authorized_center_ids, get_current_user
from .contracts import page_limit
from .database import get_db
from .models import CentroSalud, Medicamento, Usuario
from .schemas import CatalogItem

router = APIRouter(prefix="/api/v1/catalog", tags=["catalog"])


@router.get("/medicamentos")
def list_medicamentos(
    limit: int = page_limit(),
    db: Session = Depends(get_db),
    user: Usuario = Security(get_current_user, scopes=["inventory:read"]),
) -> list[CatalogItem]:
    if not authorized_center_ids(user):
        return []
    items = db.scalars(select(Medicamento).order_by(Medicamento.nombre).limit(limit))
    return [CatalogItem(id=item.id, nombre=item.nombre) for item in items]


@router.get("/centros-salud")
def list_centros_salud(
    limit: int = page_limit(),
    db: Session = Depends(get_db),
    user: Usuario = Security(get_current_user, scopes=["inventory:read"]),
) -> list[CatalogItem]:
    centers = authorized_center_ids(user)
    if not centers:
        return []
    items = db.scalars(
        select(CentroSalud)
        .where(CentroSalud.id.in_(centers))
        .order_by(CentroSalud.nombre)
    ).fetchmany(limit)
    return [CatalogItem(id=item.id, nombre=item.nombre) for item in items]
