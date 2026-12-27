from typing import Annotated

from fastapi import Depends, HTTPException, Security, status
from fastapi.security import OAuth2PasswordBearer, SecurityScopes
from jwt.exceptions import InvalidTokenError
from sqlalchemy.orm import Session

from ...database import get_db
from ...infrastructure.auth.jwt_adapter import JwtAdapter
from ...models import Usuario
from .use_cases import validate_scope

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/v1/token",
    scopes={
        "inventory:read": "Consultar inventario",
        "inventory:write": "Actualizar inventario",
        "alerts:manage": "Gestionar alertas",
    },
)


def get_current_user(
    security_scopes: SecurityScopes,
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Session = Depends(get_db),
) -> Usuario:
    try:
        return validate_scope(token, security_scopes.scopes, db, JwtAdapter())
    except InvalidTokenError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales inválidas",
            headers={"WWW-Authenticate": "Bearer"},
        ) from error


def require_scope(scope: str):
    def dependency(
        current_user: Annotated[Usuario, Security(get_current_user, scopes=[scope])],
    ) -> Usuario:
        return current_user

    return dependency


def authorized_center_ids(user: Usuario) -> set[int]:
    """Return only explicitly assigned centers; no assignment means no access."""
    return {center.id for center in user.centros}
