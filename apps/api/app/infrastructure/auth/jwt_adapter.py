import os
from datetime import UTC, datetime, timedelta
from typing import Any

import jwt

_configured_secret_key = os.getenv("SECRET_KEY")
if not _configured_secret_key:
    raise RuntimeError("SECRET_KEY must be configured before starting the API")
SECRET_KEY: str = _configured_secret_key

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


class JwtAdapter:
    """JWT encode/decode boundary for the authentication application."""

    def __init__(self, secret_key: str = SECRET_KEY, algorithm: str = ALGORITHM):
        self.secret_key = secret_key
        self.algorithm = algorithm

    def encode(self, username: str, scopes: list[str]) -> str:
        expires = datetime.now(UTC) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        return jwt.encode(
            {"sub": username, "scope": " ".join(scopes), "exp": expires},
            self.secret_key,
            algorithm=self.algorithm,
        )

    def decode(self, token: str) -> dict[str, Any]:
        return jwt.decode(token, self.secret_key, algorithms=[self.algorithm])


def create_access_token(username: str, scopes: list[str]) -> str:
    return JwtAdapter().encode(username, scopes)
