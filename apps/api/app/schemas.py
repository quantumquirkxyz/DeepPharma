from datetime import datetime
from typing import Any, Literal

from pydantic import AliasChoices, BaseModel, ConfigDict, Field, StrictInt


class InventoryCreate(BaseModel):
    medicamento_id: StrictInt = Field(gt=0)
    centro_salud_id: StrictInt = Field(gt=0)
    stock_actual: StrictInt = Field(ge=0)
    expected_version: StrictInt | None = Field(default=None, ge=1)


class InventoryRead(InventoryCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    version: int
    actualizado_en: datetime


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


class PredictionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    inventario_id: int
    probabilidad: float
    nivel: str
    horizonte_dias: int
    modelo_version: str
    generado_en: datetime
    dias_cobertura: float | None = None
    origen: str
    trace_id: str | None = Field(default=None, serialization_alias="traceId")
    run_id: str | None = None
    risk_level: str | None = None
    risk_origin: str | None = None
    risk_result_state: str | None = None
    inventory_state: str | None = None
    vigencia: str | None = None
    fecha_corte: datetime | None = None
    limitaciones: list[str] = Field(default_factory=list)


class RiskRunCreate(BaseModel):
    """Synchronous CU-03 request; scheduler calls the same contract with PROGRAMADA."""

    origin: Literal["MANUAL", "PROGRAMADA"] = Field(
        default="MANUAL", validation_alias=AliasChoices("origin", "origen")
    )
    centro_salud_id: StrictInt | None = Field(default=None, gt=0)
    medicamento_id: StrictInt | None = Field(default=None, gt=0)
    unidades_consumidas: StrictInt | None = Field(default=None, ge=0)
    dias_validos: StrictInt | None = Field(default=None, gt=0, le=365)
    ventana_dias: StrictInt = Field(default=30, gt=0, le=365)
    horizonte_dias: StrictInt = Field(default=30, gt=0, le=365)
    modelo_version: str = Field(default="baseline-rules-1", min_length=1, max_length=80)
    fecha_corte: datetime | None = None
    motivo: str | None = Field(default=None, max_length=500)
    fallback_enabled: bool = False
    fallback_approved: bool = False
    model_available: bool = True


class RiskRunRead(BaseModel):
    run_id: str
    trace_id: str
    origin: str
    run_state: str
    created_at: datetime | None = None
    updated_at: datetime | None = None
    fecha_corte: datetime | None = None
    horizonte_dias: int
    modelo_version: str
    procesados: int = 0
    indeterminados: int = 0
    limitaciones: list[str] = Field(default_factory=list)
    resultados: list[dict[str, Any]] = Field(default_factory=list)
    history: list[dict[str, Any]] = Field(default_factory=list)


class AlertRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    inventario_id: int
    prediccion_id: int
    nivel: str
    estado: str
    creada_en: datetime
    medicamento_id: int | None = None
    medicamento: str | None = None
    centro_salud_id: int | None = None
    centro_salud: str | None = None
    risk_level: str | None = None
    risk_origin: str | None = None
    risk_result_state: str | None = None
    inventory_state: str | None = None
    vigencia: str | None = None
    fecha_corte: datetime | None = None
    probabilidad: float | None = None
    dias_cobertura: float | None = None
    horizonte_dias: int | None = None
    modelo_version: str | None = None
    limitaciones: list[str] = Field(default_factory=list)
    explicacion: dict[str, Any] | None = None
    accion_sugerida: str | None = None


class AlertDashboardRead(BaseModel):
    estado: Literal["DATOS", "VACIO"]
    criterio_prioridad: str
    items: list[AlertRead] = Field(default_factory=list)


class AlertUpdate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    estado: str = Field(min_length=1, max_length=30)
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


class PageMeta(BaseModel):
    offset: int = Field(ge=0)
    limit: int = Field(ge=1, le=200)
    total: int = Field(ge=0)
    estado: Literal["DATOS", "VACIO"]


class PredictionPage(BaseModel):
    meta: PageMeta
    items: list[PredictionRead] = Field(default_factory=list)


class AlertPage(BaseModel):
    meta: PageMeta
    items: list[AlertRead] = Field(default_factory=list)


class AdminUserRead(BaseModel):
    id: int
    username: str
    rol: str
    activo: bool
    centros_salud: list[int] = Field(default_factory=list)


class AdminRoleRead(BaseModel):
    rol: str
    scopes: list[str] = Field(default_factory=list)


class AdminUserPage(BaseModel):
    meta: PageMeta
    items: list[AdminUserRead] = Field(default_factory=list)


class ReportRead(BaseModel):
    operation: str
    status: Literal["DATOS", "VACIO", "ERROR"]
    trace_id: str
    data: dict[str, Any] = Field(default_factory=dict)
    errors: list[dict[str, Any]] = Field(default_factory=list)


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
