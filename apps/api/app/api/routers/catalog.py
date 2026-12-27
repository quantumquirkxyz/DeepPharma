from fastapi import APIRouter, Depends, Query, Security
from sqlalchemy.orm import Session

from ...application.auth.dependencies import (
    authorized_center_ids,
    get_current_user,
)
from ...application.catalog.use_cases import list_health_centers, list_medicines
from ...database import get_db
from ...models import Usuario
from ...schemas import CatalogItem

router = APIRouter(prefix="/api/v1/catalog", tags=["catalog"])


@router.get("/medicamentos")
def list_medicamentos(
    limit: int = Query(default=100, ge=1, le=100),
    db: Session = Depends(get_db),
    user: Usuario = Security(get_current_user, scopes=["inventory:read"]),
) -> list[CatalogItem]:
    entries = list_medicines(db, authorized_center_ids(user), limit)
    return [CatalogItem(id=entry.id, nombre=entry.name) for entry in entries]


@router.get("/centros-salud")
def list_centros_salud(
    limit: int = Query(default=100, ge=1, le=100),
    db: Session = Depends(get_db),
    user: Usuario = Security(get_current_user, scopes=["inventory:read"]),
) -> list[CatalogItem]:
    entries = list_health_centers(db, authorized_center_ids(user), limit)
    return [CatalogItem(id=entry.id, nombre=entry.name) for entry in entries]
