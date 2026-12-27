from typing import Any

from fastapi import APIRouter, Depends
from fastapi.responses import Response
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from ...application.auth.use_cases import issue_token
from ...database import get_db
from ...schemas import ErrorResponse

router = APIRouter()


def _openapi_errors() -> dict[int | str, dict[str, Any]]:
    return {
        code: {"model": ErrorResponse}
        for code in (400, 401, 403, 404, 409, 422, 429, 500)
    }


@router.post("/api/v1/token", tags=["auth"], responses=_openapi_errors())
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    return issue_token(form_data, db)


@router.post("/token", tags=["auth"], include_in_schema=False)
def legacy_login(
    response: Response,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Compatibility alias; clients must migrate to /api/v1/token."""
    response.headers["Deprecation"] = "true"
    response.headers["Link"] = "</api/v1/token>; rel=successor-version"
    return issue_token(form_data, db)
