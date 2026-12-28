"""Application orchestration for risk evaluation."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from ...domain.inventory.ports import InventoryReadModel
from ...domain.risk import calculate_coverage, classify_stock
from ...models import AlertaDesabastecimiento, PrediccionRiesgo


def evaluate_inventory(
    db: Session,
    inventory: InventoryReadModel,
    trace_id: str,
    unidades_consumidas: int | None = None,
    dias_validos: int | None = None,
    ventana_dias: int = 30,
    critical_threshold: int = 10,
    medium_threshold: int = 30,
    idempotency_key: str | None = None,
    idempotency_fingerprint: str | None = None,
    idempotency_user_id: int | None = None,
) -> tuple[PrediccionRiesgo, AlertaDesabastecimiento | None]:
    """Persist one deterministic risk evaluation from an inventory port DTO."""
    coverage = calculate_coverage(
        inventory.stock_actual,
        unidades_consumidas,
        dias_validos,
        ventana_dias=ventana_dias,
    )
    if coverage is None:
        level, probability = "INDETERMINADO", 0.0
    else:
        level, probability = classify_stock(
            inventory.stock_actual,
            critical_threshold=critical_threshold,
            medium_threshold=medium_threshold,
        )
    prediction = PrediccionRiesgo(
        inventario_id=inventory.inventory_id,
        probabilidad=probability,
        nivel=level,
        horizonte_dias=ventana_dias,
        modelo_version="baseline-rules-1",
        dias_cobertura=coverage,
        limitaciones=(
            []
            if coverage is not None
            else ["Cobertura indeterminada: faltan unidades_consumidas o dias_validos"]
        ),
        origen="BASELINE_DETERMINISTA",
        trace_id=trace_id,
        idempotency_key=idempotency_key,
        idempotency_fingerprint=idempotency_fingerprint,
        idempotency_user_id=idempotency_user_id,
    )
    db.add(prediction)
    db.flush()
    alert = None
    if level == "CRITICA":
        active_alert = db.scalars(
            select(AlertaDesabastecimiento).where(
                AlertaDesabastecimiento.inventario_id == inventory.inventory_id,
                AlertaDesabastecimiento.estado.not_in(["RESUELTA", "DESCARTADA"]),
            )
        ).first()
        if active_alert is None:
            alert = AlertaDesabastecimiento(
                inventario_id=inventory.inventory_id,
                prediccion_id=prediction.id,
                nivel=level,
                estado="NUEVA",
            )
            db.add(alert)
        else:
            alert = active_alert
    return prediction, alert
