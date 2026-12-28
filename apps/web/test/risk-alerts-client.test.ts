import assert from "node:assert/strict";
import test from "node:test";

import { loadInventory } from "../features/inventory/inventory-client";
import type { DashboardFilters } from "../features/shared/types";
import {
  deriveRiskView,
  inventoryUsedByRiskAlerts,
  loadAlertHistory,
  loadRiskData,
  transitionAlert,
} from "../features/risk-alerts/risk-alerts-client";

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

const inventory = {
  id: 101,
  medicamento_id: 7,
  centro_salud_id: 3,
  stock_actual: 12,
  periodo: "2026-12",
  actualizado_en: "2026-12-08T10:00:00Z",
  version: 2,
  estado: "ACTUAL",
  provenance: {
    fuente: "registro manual",
    actor: "qa",
    registrado_en: "2026-12-08T10:00:00Z",
  },
};

const alert = {
  id: 301,
  inventario_id: 101,
  prediccion_id: 201,
  nivel: "MEDIA" as const,
  estado: "NUEVA" as const,
  creada_en: "2026-12-08T10:00:00Z",
};

const prediction = {
  id: 201,
  inventario_id: 101,
  nivel: "MEDIA" as const,
  modelo_version: "baseline-v1",
  origen: "BASELINE_DETERMINISTA",
  generado_en: "2026-12-08T10:00:00Z",
  dias_cobertura: 2.5,
  limitaciones: ["fixture de prueba"],
};

const filters: DashboardFilters = {
  medicineId: "",
  centerId: "",
  period: "",
  date: "",
  inventoryState: "",
  level: "",
  alertState: "",
};

test("risk view consumes the actual migrated inventory adapter shape", async () => {
  const mockFetch = (async (input: RequestInfo | URL, init?: RequestInit) => {
    const request = new Request(input, init);
    const path = new URL(request.url).pathname;
    if (path === "/api/v1/inventory") return jsonResponse([inventory]);
    if (path === "/api/v1/alerts") return jsonResponse([alert]);
    if (path === "/api/v1/predictions") return jsonResponse([prediction]);
    throw new Error(`Unexpected request: ${request.method} ${path}`);
  }) as unknown as typeof globalThis.fetch;

  const [inventoryItems, riskData] = await Promise.all([
    loadInventory({
      baseUrl: "http://api.test",
      token: "sdk-token",
      fetch: mockFetch,
    }),
    loadRiskData({
      baseUrl: "http://api.test",
      token: "sdk-token",
      fetch: mockFetch,
    }),
  ]);
  const inventoryById = new Map(inventoryItems.map((item) => [item.id, item]));
  const riskView = deriveRiskView({
    alerts: riskData.alerts,
    predictions: riskData.predictions,
    visibleInventoryIds: new Set(inventoryItems.map((item) => item.id)),
    appliedFilters: filters,
  });

  assert.deepEqual(
    inventoryUsedByRiskAlerts(inventoryById, riskData.alerts[0]!),
    {
      id: 101,
      medicamento_id: 7,
      centro_salud_id: 3,
      estado: "ACTUAL",
    },
  );
  assert.equal(riskView.visibleAlerts[0]?.inventario_id, 101);
  assert.equal(riskView.visiblePredictions[0]?.inventario_id, 101);
  assert.equal(riskView.riskCounts.MEDIA, 1);
  assert.equal(riskView.hasMediumAlerts, true);
});

test("risk SDK adapter preserves an alert transition and audit history", async () => {
  const requests: Request[] = [];
  const mockFetch = (async (input: RequestInfo | URL, init?: RequestInit) => {
    const request = new Request(input, init);
    requests.push(request);
    const path = new URL(request.url).pathname;
    if (request.method === "PATCH") {
      return jsonResponse({ ...alert, estado: "RECONOCIDA" });
    }
    if (path.endsWith("/history")) {
      return jsonResponse([
        {
          id: 302,
          estado_anterior: "NUEVA",
          estado_nuevo: "RECONOCIDA",
          actor: "qa",
          observacion: "Revisión E2E",
          fecha: "2026-12-08T10:05:00Z",
          correlationId: "corr-1",
        },
      ]);
    }
    throw new Error(`Unexpected request: ${request.method} ${path}`);
  }) as unknown as typeof globalThis.fetch;

  const options = {
    baseUrl: "http://api.test",
    token: "sdk-token",
    fetch: mockFetch,
  };
  const updated = await transitionAlert(options, 301, {
    estado: "RECONOCIDA",
    observacion: "Revisión E2E",
    correlation_id: "corr-1",
  });
  const history = await loadAlertHistory(options, 301);

  assert.equal(updated.estado, "RECONOCIDA");
  assert.equal(history[0]?.estado_nuevo, "RECONOCIDA");
  assert.equal(history[0]?.correlationId, "corr-1");
  assert.equal(requests[0]?.method, "PATCH");
  assert.equal(new URL(requests[0]!.url).pathname, "/api/v1/alerts/301");
  assert.deepEqual(await requests[0]!.json(), {
    estado: "RECONOCIDA",
    observacion: "Revisión E2E",
    correlation_id: "corr-1",
  });
  assert.equal(
    new URL(requests[1]!.url).pathname,
    "/api/v1/alerts/301/history",
  );
});
