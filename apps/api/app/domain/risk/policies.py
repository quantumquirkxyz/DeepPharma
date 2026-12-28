"""Pure, side-effect-free policies for the deterministic risk baseline."""

TRANSITIONS = {
    "NUEVA": {"RECONOCIDA", "EN_REVISION", "DESCARTADA"},
    "RECONOCIDA": {"EN_REVISION", "DESCARTADA"},
    "EN_REVISION": {"RESUELTA", "DESCARTADA"},
}


def calculate_coverage(
    stock_disponible: int,
    unidades_consumidas: int | None,
    dias_validos: int | None,
    *,
    ventana_dias: int = 30,
) -> float | None:
    """Calculate stock coverage; ``None`` means ``INDETERMINADO``."""
    if (
        unidades_consumidas is None
        or dias_validos is None
        or unidades_consumidas <= 0
        or dias_validos <= 0
        or dias_validos > ventana_dias
    ):
        return None
    consumo_diario = unidades_consumidas / dias_validos
    return stock_disponible / consumo_diario


def classify_stock(
    stock: int,
    *,
    critical_threshold: int = 10,
    medium_threshold: int = 30,
) -> tuple[str, float]:
    """Apply the isolated ``baseline-rules-1`` deterministic policy."""
    if stock <= critical_threshold:
        return "CRITICA", 0.95
    if stock <= medium_threshold:
        return "MEDIA", 0.65
    return "BAJA", 0.15
