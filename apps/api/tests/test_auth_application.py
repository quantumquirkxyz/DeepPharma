import os

import pytest
from fastapi import HTTPException

os.environ.setdefault("SECRET_KEY", "test-only-key-with-at-least-32-bytes")

from app.application.auth.use_cases import to_scope_names, validate_scope_claims


def test_role_scope_derivation_preserves_existing_permissions() -> None:
    assert to_scope_names("farmaceutico") == [
        "inventory:read",
        "inventory:write",
        "alerts:manage",
    ]
    assert to_scope_names("ingeniero_ml") == ["inventory:read"]


def test_validate_scope_allows_every_required_scope() -> None:
    validate_scope_claims(
        ["inventory:read", "inventory:write"],
        ["inventory:read", "inventory:write"],
    )


def test_validate_scope_rejects_missing_scope() -> None:
    with pytest.raises(HTTPException) as error:
        validate_scope_claims(["inventory:read"], ["alerts:manage"])

    assert error.value.status_code == 403
    assert error.value.detail == "Permiso insuficiente"
