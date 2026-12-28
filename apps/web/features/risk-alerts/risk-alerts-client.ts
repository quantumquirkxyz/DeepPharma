import { createApiClient } from "@deeppharma/ts-sdk";

import type {
  AlertItem,
  AlertState,
  DashboardFilters,
  InventoryItem,
  PredictionItem,
  Revision,
} from "../shared/types";

export type RiskAlertsClientOptions = {
  baseUrl: string;
  token: string;
  signal?: AbortSignal;
  fetch?: typeof globalThis.fetch;
};

export type RiskData = {
  alerts: AlertItem[];
  predictions: PredictionItem[];
};

export type RiskView = {
  visibleAlerts: AlertItem[];
  visiblePredictions: PredictionItem[];
  riskCounts: Record<"CRITICA" | "MEDIA" | "BAJA" | "INDETERMINADO", number>;
  hasMediumAlerts: boolean;
};

type ApiErrorBody = {
  detail?: string;
  message?: string;
  traceId?: string | null;
};

export class RiskAlertsRequestError extends Error {
  readonly status: number;
  readonly traceId?: string;

  constructor(status: number, body?: ApiErrorBody) {
    super(
      body?.detail ??
        body?.message ??
        `La consulta no pudo completarse (${status}).`,
    );
    this.name = "RiskAlertsRequestError";
    this.status = status;
    this.traceId = body?.traceId ?? undefined;
  }
}

function requestError(
  response: Response,
  data: unknown,
): RiskAlertsRequestError {
  return new RiskAlertsRequestError(
    response.status,
    data as ApiErrorBody | undefined,
  );
}

function normalizeAlert(item: {
  id: number;
  inventario_id: number;
  prediccion_id: number;
  nivel: AlertItem["nivel"];
  estado: AlertState;
  creada_en: string;
}): AlertItem {
  return {
    id: item.id,
    inventario_id: item.inventario_id,
    prediccion_id: item.prediccion_id,
    nivel: item.nivel,
    estado: item.estado,
    creada_en: item.creada_en,
  };
}

function normalizePrediction(item: {
  id: number;
  inventario_id: number;
  nivel: PredictionItem["nivel"];
  modelo_version: string;
  origen: string;
  generado_en: string;
  dias_cobertura?: number | null;
  limitaciones?: string[];
  traceId?: string | null;
}): PredictionItem {
  return {
    id: item.id,
    inventario_id: item.inventario_id,
    nivel: item.nivel,
    modelo_version: item.modelo_version,
    origen: item.origen,
    generado_en: item.generado_en,
    dias_cobertura: item.dias_cobertura ?? null,
    limitaciones: item.limitaciones ?? [],
    ...(item.traceId ? { traceId: item.traceId } : {}),
  };
}

function normalizeRevision(item: {
  id: number;
  estado_anterior: string;
  estado_nuevo: string;
  actor: string;
  observacion: string | null;
  fecha: string;
  traceId?: string | null;
  correlationId?: string | null;
}): Revision {
  return {
    id: item.id,
    estado_anterior: item.estado_anterior,
    estado_nuevo: item.estado_nuevo,
    actor: item.actor,
    observacion: item.observacion,
    fecha: item.fecha,
    ...(item.traceId ? { traceId: item.traceId } : {}),
    correlationId: item.correlationId ?? null,
  };
}

export async function loadRiskData(
  options: RiskAlertsClientOptions,
): Promise<RiskData> {
  const api = createApiClient(options);
  const [alerts, predictions] = await Promise.all([
    api.GET("/api/v1/alerts", { signal: options.signal }),
    api.GET("/api/v1/predictions", { signal: options.signal }),
  ]);

  if (!alerts.response.ok || !alerts.data) {
    throw requestError(
      alerts.response,
      "error" in alerts ? alerts.error : alerts.data,
    );
  }
  if (!predictions.response.ok || !predictions.data) {
    throw requestError(
      predictions.response,
      "error" in predictions ? predictions.error : predictions.data,
    );
  }

  return {
    alerts: alerts.data.map(normalizeAlert),
    predictions: predictions.data.map(normalizePrediction),
  };
}

export async function loadAlertHistory(
  options: RiskAlertsClientOptions,
  alertId: number,
): Promise<Revision[]> {
  const api = createApiClient(options);
  const result = await api.GET("/api/v1/alerts/{alert_id}/history", {
    params: { path: { alert_id: alertId } },
    signal: options.signal,
  });

  if (!result.response.ok || !result.data) {
    throw requestError(
      result.response,
      "error" in result ? result.error : result.data,
    );
  }

  return result.data.map(normalizeRevision);
}

export type AlertTransition = {
  estado: AlertState;
  observacion: string;
  correlation_id: string;
};

export async function transitionAlert(
  options: RiskAlertsClientOptions,
  alertId: number,
  body: AlertTransition,
): Promise<AlertItem> {
  const api = createApiClient(options);
  const result = await api.PATCH("/api/v1/alerts/{alert_id}", {
    params: { path: { alert_id: alertId } },
    body,
    signal: options.signal,
  });

  if (!result.response.ok || !result.data) {
    throw requestError(
      result.response,
      "error" in result ? result.error : result.data,
    );
  }

  return normalizeAlert(result.data);
}

export async function evaluateRisk(
  options: RiskAlertsClientOptions,
): Promise<PredictionItem[]> {
  const api = createApiClient(options);
  const result = await api.POST("/api/v1/risk/evaluate", {
    signal: options.signal,
  });

  if (!result.response.ok || !result.data) {
    throw requestError(
      result.response,
      "error" in result ? result.error : result.data,
    );
  }

  return result.data.map(normalizePrediction);
}

export function deriveRiskView({
  alerts,
  predictions,
  visibleInventoryIds,
  appliedFilters,
}: {
  alerts: AlertItem[];
  predictions: PredictionItem[];
  visibleInventoryIds: Set<number>;
  appliedFilters: DashboardFilters;
}): RiskView {
  const priority = { CRITICA: 0, MEDIA: 1, BAJA: 2, INDETERMINADO: 3 };
  const visibleAlerts = alerts
    .filter(
      (alert) =>
        visibleInventoryIds.has(alert.inventario_id) &&
        (!appliedFilters.level || alert.nivel === appliedFilters.level) &&
        (!appliedFilters.alertState ||
          alert.estado === appliedFilters.alertState),
    )
    .sort(
      (left, right) =>
        (priority[left.nivel as keyof typeof priority] ?? 4) -
        (priority[right.nivel as keyof typeof priority] ?? 4),
    );
  const visiblePredictions = predictions.filter(
    (prediction) =>
      visibleInventoryIds.has(prediction.inventario_id) &&
      (!appliedFilters.level || prediction.nivel === appliedFilters.level),
  );
  const riskCounts = {
    CRITICA: 0,
    MEDIA: 0,
    BAJA: 0,
    INDETERMINADO: 0,
  };
  for (const alert of alerts) {
    if (
      visibleInventoryIds.has(alert.inventario_id) &&
      (!appliedFilters.alertState ||
        alert.estado === appliedFilters.alertState) &&
      alert.nivel in riskCounts
    ) {
      riskCounts[alert.nivel as keyof typeof riskCounts] += 1;
    }
  }

  return {
    visibleAlerts,
    visiblePredictions,
    riskCounts,
    hasMediumAlerts: alerts.some(
      (alert) =>
        visibleInventoryIds.has(alert.inventario_id) &&
        alert.nivel === "MEDIA" &&
        (!appliedFilters.alertState ||
          alert.estado === appliedFilters.alertState),
    ),
  };
}

export function inventoryUsedByRiskAlerts(
  inventoryById: Map<number, InventoryItem>,
  alert: AlertItem,
):
  | Pick<InventoryItem, "id" | "medicamento_id" | "centro_salud_id" | "estado">
  | undefined {
  const inventory = inventoryById.get(alert.inventario_id);
  if (!inventory) return undefined;
  return {
    id: inventory.id,
    medicamento_id: inventory.medicamento_id,
    centro_salud_id: inventory.centro_salud_id,
    estado: inventory.estado,
  };
}
