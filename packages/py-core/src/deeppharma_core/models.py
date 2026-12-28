from datetime import datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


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


class TokenResponse(BaseModel):
    access_token: str
    token_type: str


class Prediction(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: int
    inventario_id: int
    probabilidad: float
    nivel: RiskLevel
    horizonte_dias: int
    modelo_version: str
    generado_en: datetime
    dias_cobertura: float | None = None
    limitaciones: list[str] = Field(default_factory=list)
    origen: str
    trace_id: str | None = Field(default=None, alias="traceId")
    adapter_outcome: AdapterOutcome | None = Field(default=None, alias="adapterOutcome")


class Alert(BaseModel):
    id: int
    inventario_id: int
    prediccion_id: int
    nivel: RiskLevel
    estado: AlertState
    creada_en: datetime


class DatasetValidationIssue(BaseModel):
    fila: int
    codigo: str
    mensaje: str


class DatasetValidationResult(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    dataset_id: int
    estado: str
    registros: int
    errores: list[DatasetValidationIssue]
    limitaciones: list[str] = Field(default_factory=list)
    trace_id: str | None = Field(default=None, alias="traceId")


JsonObject = dict[str, Any]
