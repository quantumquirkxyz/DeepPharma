from datetime import datetime

from pydantic import AliasChoices, BaseModel, ConfigDict, Field, StrictInt

from .contracts import AdapterOutcome, AlertState, RiskLevel

MODEL_CARD_REF = "docs/architecture/model-cards.md#baseline-rules-1"


class ErrorResponse(BaseModel):
    code: str
    message: str
    details: list[dict[str, object]] = Field(default_factory=list)
    trace_id: str = Field(serialization_alias="traceId")


class CatalogItem(BaseModel):
    id: int
    nombre: str


class InventoryCreate(BaseModel):
    medicamento_id: StrictInt = Field(gt=0)
    centro_salud_id: StrictInt = Field(gt=0)
    stock_actual: StrictInt = Field(ge=0)
    periodo: str | None = Field(default=None, max_length=80)
    expected_version: StrictInt | None = Field(default=None, ge=1)


class InventoryProvenanceRead(BaseModel):
    fuente: str
    actor: str
    registrado_en: datetime
    trace_id: str | None = Field(default=None, serialization_alias="traceId")
    previous_hash: str | None = None
    integrity_hash: str | None = None


class InventoryRead(InventoryCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    version: int
    actualizado_en: datetime
    estado: str = "ACTUAL"
    provenance: InventoryProvenanceRead | None = None


class InventoryHistoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    inventario_id: int
    stock_anterior: int
    stock_nuevo: int
    fuente: str
    actor: str
    registrado_en: datetime
    trace_id: str | None = Field(default=None, serialization_alias="traceId")
    previous_hash: str | None = None
    integrity_hash: str | None = None
    medicamento_id: int
    centro_salud_id: int
    periodo: str | None = None
    version: int | None = None
    estado: str | None = None
    actualizado_en: datetime | None = None


class PredictionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    inventario_id: int
    probabilidad: float
    nivel: RiskLevel
    horizonte_dias: int
    modelo_version: str
    model_card_ref: str = Field(
        default=MODEL_CARD_REF,
        serialization_alias="modelCardRef",
        description="Documentation reference for the emitted model version.",
    )
    generado_en: datetime
    dias_cobertura: float | None = None
    limitaciones: list[str] = Field(default_factory=list)
    origen: str
    trace_id: str | None = Field(default=None, serialization_alias="traceId")
    adapter_outcome: AdapterOutcome | None = Field(
        default=None, serialization_alias="adapterOutcome"
    )


class AlertRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    inventario_id: int
    prediccion_id: int
    nivel: RiskLevel
    estado: AlertState
    creada_en: datetime


class AlertUpdate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    estado: AlertState
    observacion: str | None = Field(
        default=None,
        max_length=500,
        validation_alias=AliasChoices("observacion", "comentario"),
    )
    correlation_id: str | None = Field(default=None, max_length=100)

    @property
    def comentario(self) -> str | None:
        """Historical request alias; RevisionAlerta stores observacion."""
        return self.observacion


class AlertManagementRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    alerta_id: int
    estado_anterior: str
    estado_nuevo: str
    actor: str
    observacion: str | None
    fecha: datetime
    trace_id: str | None = Field(default=None, serialization_alias="traceId")
    correlation_id: str | None = Field(
        default=None, serialization_alias="correlationId"
    )
    previous_hash: str | None = None
    integrity_hash: str | None = None
