from dataclasses import dataclass
from datetime import datetime
from typing import Any, Protocol, runtime_checkable


@dataclass(frozen=True)
class InventoryReadModel:
    """Stable inventory data for consumers outside the inventory context."""

    inventory_id: int
    medicamento_id: int
    centro_salud_id: int
    stock_actual: int
    version: int
    periodo: str | None
    actualizado_en: datetime | None


class InventoryVersionConflictError(RuntimeError):
    """Raised when an inventory update does not match the expected version."""


class InventoryExpectedVersionError(InventoryVersionConflictError):
    """Raised when an existing row is updated without a valid expected version."""


@runtime_checkable
class InventoryWritePort(Protocol):
    """Transactional inventory write boundary for cross-context consumers."""

    def upsert_with_history(
        self,
        session: Any,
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
        """Upsert current stock and append history without committing."""


@runtime_checkable
class InventoryReadPort(Protocol):
    """Scoped inventory read and join-support boundary."""

    def scoped_inventory(
        self, session: Any, center_ids: set[int]
    ) -> list[InventoryReadModel]:
        """Return stable inventory DTOs for authorized centers."""

    def inventory_join_keys(
        self, session: Any, center_ids: set[int]
    ) -> list[InventoryReadModel]:
        """Return stable identifiers/fields suitable for consumer joins."""


@runtime_checkable
class InventoryPort(InventoryWritePort, InventoryReadPort, Protocol):
    """Combined port used by inventory's cross-context consumers."""
