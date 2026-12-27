from sqlalchemy import select
from sqlalchemy.orm import Session

from ...domain.catalog.entities import CatalogEntry
from ...models import CentroSalud, Medicamento


class SqlAlchemyCatalogRepository:
    """SQLAlchemy persistence adapter for catalog queries."""

    def __init__(self, db: Session):
        self.db = db

    def medicines(self, limit: int) -> list[CatalogEntry]:
        items = self.db.scalars(
            select(Medicamento).order_by(Medicamento.nombre).limit(limit)
        )
        return [CatalogEntry(id=item.id, name=item.nombre) for item in items]

    def health_centers(self, center_ids: set[int], limit: int) -> list[CatalogEntry]:
        items = self.db.scalars(
            select(CentroSalud)
            .where(CentroSalud.id.in_(center_ids))
            .order_by(CentroSalud.nombre)
        ).fetchmany(limit)
        return [CatalogEntry(id=item.id, name=item.nombre) for item in items]
