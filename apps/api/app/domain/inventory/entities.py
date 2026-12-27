from dataclasses import dataclass
from datetime import UTC, datetime


@dataclass(frozen=True)
class InventorySnapshot:
    """Current stock state exposed independently of persistence."""

    id: int
    medicamento_id: int
    centro_salud_id: int
    stock_actual: int
    version: int
    periodo: str | None
    actualizado_en: datetime | None


def inventory_state(periodo: str | None) -> str:
    """Classify a stock period without coupling the policy to SQLAlchemy."""
    if periodo is None:
        return "ACTUAL"
    return (
        "ACTUAL" if periodo == datetime.now(UTC).strftime("%Y-%m") else "DESACTUALIZADO"
    )
