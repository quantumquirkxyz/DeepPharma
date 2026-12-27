from sqlalchemy import select, update
from sqlalchemy.orm import Session

from ...domain.inventory.entities import inventory_state
from ...domain.inventory.ports import (
    InventoryExpectedVersionError,
    InventoryReadModel,
    InventoryVersionConflictError,
)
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

    def upsert_with_history(
        self,
        session: Session,
        *,
        medicamento_id: int,
        centro_salud_id: int,
        stock_actual: int,
        expected_version: int | None,
        fuente: str,
        actor: str,
        trace_id: str,
        periodo: str | None = None,
    ) -> InventoryReadModel:
        """Apply a caller-owned transaction and append one history record."""
        inventory = (
            session.query(InventarioActual)
            .filter_by(
                medicamento_id=medicamento_id,
                centro_salud_id=centro_salud_id,
            )
            .one_or_none()
        )
        previous_stock = inventory.stock_actual if inventory is not None else 0
        if inventory is None:
            inventory = InventarioActual(
                medicamento_id=medicamento_id,
                centro_salud_id=centro_salud_id,
                stock_actual=stock_actual,
                periodo=periodo,
            )
            session.add(inventory)
            session.flush()
        else:
            if expected_version is None:
                raise InventoryExpectedVersionError(
                    "expected_version is required for inventory updates"
                )
            result = session.execute(
                update(InventarioActual)
                .where(
                    InventarioActual.id == inventory.id,
                    InventarioActual.version == expected_version,
                )
                .values(
                    stock_actual=stock_actual,
                    version=InventarioActual.version + 1,
                    **({"periodo": periodo} if periodo is not None else {}),
                )
            )
            if getattr(result, "rowcount", 0) != 1:
                raise InventoryVersionConflictError(
                    "inventory version does not match expected_version"
                )
            session.refresh(inventory)

        session.add(
            RegistroInventario(
                inventario_id=inventory.id,
                stock_anterior=previous_stock,
                stock_nuevo=stock_actual,
                fuente=fuente,
                actor=actor,
                trace_id=trace_id,
                periodo=inventory.periodo,
                version=inventory.version,
                estado=inventory_state(inventory.periodo),
                actualizado_en=inventory.actualizado_en,
            )
        )
        session.flush()
        return self._read_model(inventory)

    def scoped_inventory(
        self, session: Session, center_ids: set[int]
    ) -> list[InventoryReadModel]:
        if not center_ids:
            return []
        records = session.scalars(
            select(InventarioActual)
            .where(InventarioActual.centro_salud_id.in_(center_ids))
            .order_by(InventarioActual.id)
        )
        return [self._read_model(record) for record in records]

    def inventory_join_keys(
        self, session: Session, center_ids: set[int]
    ) -> list[InventoryReadModel]:
        """Expose stable keys and fields without exposing ORM entities."""
        return self.scoped_inventory(session, center_ids)

    @staticmethod
    def _read_model(inventory: InventarioActual) -> InventoryReadModel:
        return InventoryReadModel(
            inventory_id=inventory.id,
            medicamento_id=inventory.medicamento_id,
            centro_salud_id=inventory.centro_salud_id,
            stock_actual=inventory.stock_actual,
            version=inventory.version,
            periodo=inventory.periodo,
            actualizado_en=inventory.actualizado_en,
        )
