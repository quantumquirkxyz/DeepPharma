"""Compatibility exports for the layered authentication boundary."""

from .application.auth.dependencies import (
    authorized_center_ids,
    get_current_user,
    oauth2_scheme,
    require_scope,
)
from .application.auth.use_cases import authenticate, issue_token, validate_scope
from .infrastructure.auth.jwt_adapter import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    ALGORITHM,
    SECRET_KEY,
    create_access_token,
)
from .infrastructure.auth.password_adapter import password_hash

token_response = issue_token

__all__ = [
    "ACCESS_TOKEN_EXPIRE_MINUTES",
    "ALGORITHM",
    "SECRET_KEY",
    "authenticate",
    "authorized_center_ids",
    "create_access_token",
    "get_current_user",
    "issue_token",
    "oauth2_scheme",
    "password_hash",
    "require_scope",
    "token_response",
    "validate_scope",
]
