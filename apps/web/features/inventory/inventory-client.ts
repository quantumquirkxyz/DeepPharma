import { createApiClient } from "@deeppharma/ts-sdk";

import type { InventoryHistoryItem, InventoryItem } from "../shared/types";

export type InventoryClientOptions = {
  baseUrl: string;
  token: string;
  signal?: AbortSignal;
  fetch?: typeof globalThis.fetch;
};

export type InventoryQuery = {
  medicamento_id?: number;
  centro_salud_id?: number;
  periodo?: string;
  fecha?: string;
  estado?: string;
};

export type InventoryUpdate = {
  medicamento_id: number;
  centro_salud_id: number;
  stock_actual: number;
  expected_version?: number;
  periodo?: string;
};

type ApiErrorBody = {
  detail?: string;
  message?: string;
  traceId?: string | null;
};

export class InventoryRequestError extends Error {
  readonly status: number;
  readonly traceId?: string;

  constructor(status: number, body?: ApiErrorBody) {
    super(
      body?.detail ??
        body?.message ??
        `La consulta no pudo completarse (${status}).`,
    );
    this.name = "InventoryRequestError";
    this.status = status;
    this.traceId = body?.traceId ?? undefined;
  }
}

function requestError(
  response: Response,
  data: unknown,
): InventoryRequestError {
  return new InventoryRequestError(
    response.status,
    data as ApiErrorBody | undefined,
  );
}

function normalizeInventory(item: {
  id: number;
  medicamento_id: number;
  centro_salud_id: number;
  stock_actual: number;
  periodo?: string | null;
  actualizado_en: string;
  version: number;
  estado: string;
  provenance?: {
    fuente: string;
    actor: string;
    registrado_en: string;
    traceId?: string | null;
    previous_hash?: string | null;
    integrity_hash?: string | null;
  } | null;
}): InventoryItem {
  return {
    id: item.id,
    medicamento_id: item.medicamento_id,
    centro_salud_id: item.centro_salud_id,
    stock_actual: item.stock_actual,
    periodo: item.periodo ?? null,
    actualizado_en: item.actualizado_en,
    version: item.version,
    estado: item.estado,
    provenance: item.provenance
      ? {
          fuente: item.provenance.fuente,
          actor: item.provenance.actor,
          registrado_en: item.provenance.registrado_en,
          ...(item.provenance.traceId
            ? { traceId: item.provenance.traceId }
            : {}),
          previous_hash: item.provenance.previous_hash ?? null,
          integrity_hash: item.provenance.integrity_hash ?? null,
        }
      : null,
  };
}

function normalizeHistory(item: {
  id: number;
  stock_anterior: number;
  stock_nuevo: number;
  fuente: string;
  actor: string;
  registrado_en: string;
  periodo?: string | null;
  version?: number | null;
  estado?: string | null;
  actualizado_en?: string | null;
  previous_hash?: string | null;
  integrity_hash?: string | null;
}): InventoryHistoryItem {
  return {
    id: item.id,
    stock_anterior: item.stock_anterior,
    stock_nuevo: item.stock_nuevo,
    fuente: item.fuente,
    actor: item.actor,
    registrado_en: item.registrado_en,
    periodo: item.periodo ?? null,
    version: item.version ?? 0,
    estado: item.estado ?? "ACTUAL",
    actualizado_en: item.actualizado_en ?? item.registrado_en,
    previous_hash: item.previous_hash ?? null,
    integrity_hash: item.integrity_hash ?? null,
  };
}

export async function loadInventory(
  options: InventoryClientOptions,
  query?: InventoryQuery,
): Promise<InventoryItem[]> {
  const api = createApiClient(options);
  const result = await api.GET("/api/v1/inventory", {
    params: { query },
    signal: options.signal,
  });

  if (!result.response.ok || !result.data) {
    throw requestError(
      result.response,
      "error" in result ? result.error : result.data,
    );
  }

  return result.data.map(normalizeInventory);
}

export async function updateInventory(
  options: InventoryClientOptions,
  body: InventoryUpdate,
): Promise<InventoryItem> {
  const api = createApiClient(options);
  const result = await api.POST("/api/v1/inventory", {
    body,
    signal: options.signal,
  });

  if (!result.response.ok || !result.data) {
    throw requestError(
      result.response,
      "error" in result ? result.error : result.data,
    );
  }

  return normalizeInventory(result.data);
}

export async function loadInventoryHistory(
  options: InventoryClientOptions,
  inventoryId: number,
): Promise<InventoryHistoryItem[]> {
  const api = createApiClient(options);
  const result = await api.GET("/api/v1/inventory/{inventory_id}/history", {
    params: { path: { inventory_id: inventoryId } },
    signal: options.signal,
  });

  if (!result.response.ok || !result.data) {
    throw requestError(
      result.response,
      "error" in result ? result.error : result.data,
    );
  }

  return result.data.map(normalizeHistory);
}
