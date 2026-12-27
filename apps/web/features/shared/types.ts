export type InventoryItem = {
  id: number;
  medicamento_id: number;
  centro_salud_id: number;
  stock_actual: number;
  periodo: string | null;
  actualizado_en: string;
  version: number;
  estado: "ACTUAL" | "DESACTUALIZADO" | string;
  provenance?: {
    fuente: string;
    actor: string;
    registrado_en: string;
    traceId?: string;
    previous_hash?: string | null;
    integrity_hash?: string | null;
  } | null;
};

export type InventoryHistoryItem = {
  id: number;
  stock_anterior: number;
  stock_nuevo: number;
  fuente: string;
  actor: string;
  registrado_en: string;
  periodo: string | null;
  version: number;
  estado: string;
  actualizado_en: string;
  previous_hash: string | null;
  integrity_hash: string | null;
};

export type CatalogItem = { id: number; nombre: string };

export type AlertState =
  "NUEVA" | "RECONOCIDA" | "EN_REVISION" | "RESUELTA" | "DESCARTADA";

export type AlertItem = {
  id: number;
  inventario_id: number;
  prediccion_id: number;
  nivel: string;
  estado: AlertState;
  creada_en: string;
};

export type PredictionItem = {
  id: number;
  inventario_id: number;
  nivel: string;
  modelo_version: string;
  origen: string;
  generado_en: string;
  dias_cobertura: number | null;
  limitaciones: string[];
  traceId?: string;
};

export type Revision = {
  id: number;
  estado_anterior: string;
  estado_nuevo: string;
  actor: string;
  observacion: string | null;
  fecha: string;
  traceId?: string;
  correlationId?: string | null;
};

export type RequestError = {
  message: string;
  traceId?: string;
  status?: number;
};

export type DashboardFilters = {
  medicineId: string;
  centerId: string;
  period: string;
  date: string;
  inventoryState: string;
  level: string;
  alertState: string;
};
