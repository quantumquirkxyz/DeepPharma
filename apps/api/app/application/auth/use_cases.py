from collections.abc import Iterable

from fastapi import HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from ...domain.auth.entities import Role, Scope, User
from ...infrastructure.auth.jwt_adapter import JwtAdapter
from ...infrastructure.auth.password_adapter import password_hash
from ...infrastructure.auth.user_repository import SqlAlchemyUserRepository


def _to_domain_user(record) -> User:
    return User(
        id=record.id,
        username=record.username,
        role=Role.from_name(record.rol),
        center_ids=frozenset(center.id for center in record.centros),
    )


def authenticate(db: Session, username: str, password: str):
    """Authenticate credentials and return the existing persistence record."""
    record = SqlAlchemyUserRepository(db).find_active_by_username(username)
    if record is None or not password_hash.verify(password, record.hashed_password):
        return None
    _to_domain_user(record)
    return record


def issue_token(
    form_data: OAuth2PasswordRequestForm,
    db: Session,
    jwt_adapter: JwtAdapter | None = None,
) -> dict[str, str]:
    """Authenticate a form and issue a token with role-derived scopes."""
    record = authenticate(db, form_data.username, form_data.password)
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user = _to_domain_user(record)
    adapter = jwt_adapter or JwtAdapter()
    return {
        "access_token": adapter.encode(
            user.username, [scope.name for scope in user.role.scopes]
        ),
        "token_type": "bearer",
    }


def validate_scope_claims(
    granted_scopes: Iterable[str], required_scopes: Iterable[str]
) -> None:
    """Apply the central all-required-scopes authorization rule."""
    granted = set(granted_scopes)
    if any(scope not in granted for scope in required_scopes):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permiso insuficiente",
        )


def validate_scope(
    token: str,
    required_scopes: Iterable[str],
    db: Session,
    jwt_adapter: JwtAdapter | None = None,
):
    """Decode a bearer token, enforce scopes, and load its active user."""
    adapter = jwt_adapter or JwtAdapter()
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Credenciales inválidas",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = adapter.decode(token)
        username = payload.get("sub")
        if not username:
            raise credentials_exception
        validate_scope_claims(str(payload.get("scope", "")).split(), required_scopes)
    except HTTPException:
        raise
    except Exception as error:
        raise credentials_exception from error

    record = SqlAlchemyUserRepository(db).find_active_by_username(str(username))
    if record is None:
        raise credentials_exception
    return record


def to_scope_names(role_name: str) -> list[str]:
    """Expose role-derived scopes for boundary tests and adapters."""
    return [scope.name for scope in Role.from_name(role_name).scopes]


def scope(name: str) -> Scope:
    return Scope(name)
