from sqlalchemy import select
from sqlalchemy.orm import Session

from ...models import InventarioActual, RegistroInventario


class SqlAlchemyInventoryRepository:
    """Persistence adapter for inventory reads and audit records."""

    def __init__(self, db: Session):
        self.db = db

    def current(self, inventory_id: int) -> InventarioActual | None:
        return self.db.get(InventarioActual, inventory_id)

    def latest_history(self, inventory_id: int) -> RegistroInventario | None:
        return self.db.scalar(
            select(RegistroInventario)
            .where(RegistroInventario.inventario_id == inventory_id)
            .order_by(RegistroInventario.id.desc())
            .limit(1)
        )
