from typing import Protocol

from sqlalchemy.orm import Session

from ...domain.catalog.entities import CatalogEntry
from ...infrastructure.catalog.repository import SqlAlchemyCatalogRepository


class CatalogRepository(Protocol):
    def medicines(self, limit: int) -> list[CatalogEntry]: ...

    def health_centers(
        self, center_ids: set[int], limit: int
    ) -> list[CatalogEntry]: ...


def _repository(
    db: Session | None, repository: CatalogRepository | None
) -> CatalogRepository:
    if repository is not None:
        return repository
    if db is None:
        raise ValueError("db is required when no catalog repository is provided")
    return SqlAlchemyCatalogRepository(db)


def list_medicines(
    db: Session | None,
    center_ids: set[int],
    limit: int,
    repository: CatalogRepository | None = None,
) -> list[CatalogEntry]:
    if not center_ids:
        return []
    repo = _repository(db, repository)
    return repo.medicines(limit)


def list_health_centers(
    db: Session | None,
    center_ids: set[int],
    limit: int,
    repository: CatalogRepository | None = None,
) -> list[CatalogEntry]:
    if not center_ids:
        return []
    repo = _repository(db, repository)
    return repo.health_centers(center_ids, limit)
