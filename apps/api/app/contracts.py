from enum import StrEnum

from fastapi import Query
from fastapi.params import Query as QueryParameter

MAX_PAGE_SIZE = 100


class DatasetState(StrEnum):
    VALID = "VALIDO"
    REJECTED = "RECHAZADO"
    INDETERMINATE = "INDETERMINADO"
    STALE = "DESACTUALIZADO"
    ERROR = "ERROR"
    EMPTY = "VACIO"
    FALLBACK = "RESPALDO"
    FAILURE = "FALLA"


class RiskLevel(StrEnum):
    CRITICAL = "CRITICA"
    MEDIUM = "MEDIA"
    LOW = "BAJA"
    INDETERMINATE = "INDETERMINADO"


class AlertState(StrEnum):
    NEW = "NUEVA"
    ACKNOWLEDGED = "RECONOCIDA"
    IN_REVIEW = "EN_REVISION"
    RESOLVED = "RESUELTA"
    DISMISSED = "DESCARTADA"


class AdapterOutcome(StrEnum):
    REGISTERED = "SIMULADO_REGISTRADO"
    ERROR = "SIMULADO_ERROR"
    TIMEOUT = "TIMEOUT"
    INCOMPATIBLE = "INCOMPATIBLE"
    RECOVERED = "RECUPERADO"


def page_limit() -> QueryParameter:
    """Shared bounded collection limit for every public list operation."""
    return Query(default=MAX_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE)
