"""Minimal administrative read surface, restricted to system administrators."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, Security
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .auth import get_current_user
from .database import get_db
from .models import Usuario
from .schemas import AdminRoleRead, AdminUserPage, AdminUserRead, PageMeta

router = APIRouter(prefix="/api/v1/admin", tags=["admin"])
MAX_LIMIT = 200
ROLE_SCOPES = {
    "administrador_sistema": [
        "inventory:read",
        "inventory:write",
        "alerts:manage",
        "models:promote",
        "admin:read",
    ],
    "farmaceutico": [
        "inventory:read",
        "inventory:write",
        "alerts:manage",
        "models:promote",
    ],
    "administrador_farmacia": ["inventory:read", "inventory:write", "models:promote"],
    "ingeniero_ml": ["inventory:read", "models:promote"],
}


def _admin(user: Usuario) -> Usuario:
    if user.rol != "administrador_sistema":
        raise HTTPException(
            status_code=403, detail="Permiso administrativo insuficiente"
        )
    return user


@router.get(
    "/users", response_model=AdminUserPage, summary="Consultar usuarios administrativos"
)
def list_users(
    db: Session = Depends(get_db),
    user: Usuario = Security(get_current_user, scopes=["admin:read"]),
    offset: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=MAX_LIMIT),
) -> dict:
    _admin(user)
    total = db.scalar(select(func.count()).select_from(Usuario)) or 0
    rows = db.scalars(
        select(Usuario).order_by(Usuario.id).offset(offset).limit(limit)
    ).all()
    items = [
        AdminUserRead(
            id=row.id,
            username=row.username,
            rol=row.rol,
            activo=row.activo,
            centros_salud=sorted(center.id for center in row.centros),
        ).model_dump()
        for row in rows
    ]
    return {
        "meta": PageMeta(
            offset=offset,
            limit=limit,
            total=total,
            estado="DATOS" if total else "VACIO",
        ),
        "items": items,
    }


@router.get(
    "/roles", response_model=list[AdminRoleRead], summary="Consultar roles y scopes"
)
def list_roles(
    user: Usuario = Security(get_current_user, scopes=["admin:read"]),
) -> list[AdminRoleRead]:
    _admin(user)
    return [
        AdminRoleRead(rol=role, scopes=scopes) for role, scopes in ROLE_SCOPES.items()
    ]


__all__ = ["router"]
