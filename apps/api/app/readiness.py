"""Database readiness checks for the public operational probes."""

from collections.abc import Callable

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from .database import SessionLocal


def database_is_usable(
    session_factory: Callable[[], Session] = SessionLocal,
) -> bool:
    """Return whether the configured database accepts a trivial query.

    This deliberately checks connectivity only. It does not inspect application
    tables, run migrations, or expose the database exception to callers.
    """

    try:
        with session_factory() as session:
            session.execute(text("SELECT 1"))
    except SQLAlchemyError:
        return False
    return True
